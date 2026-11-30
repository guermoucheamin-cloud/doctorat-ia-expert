import json
import tempfile
import unittest
from pathlib import Path
from src.question_workbench import QuestionWorkbench, validate_candidate


def candidate():
    return {"id": "ia-test-001", "track": "ia", "topic": "SVM",
            "prompt": "Dans un SVM à marge souple, quel effet général produit une augmentation de C ?",
            "difficulty": "avancé",
            "choices": {"A": "Une pénalisation plus forte des erreurs d'entraînement",
                        "B": "Une marge toujours plus large", "C": "La suppression du noyau",
                        "D": "La disparition des vecteurs de support"},
            "answer": "A",
            "explanation": "Une valeur élevée de C pénalise davantage les violations de marge et favorise l'ajustement aux données d'entraînement."}


class WorkbenchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        for track in ("ia", "ro", "communes"):
            (self.root / f"questions_{track}.json").write_text(
                json.dumps({"schema_version": "1.0", "language": "fr",
                            "title": track, "track": track, "question_count": 0,
                            "questions": []}), encoding="utf-8")
        self.workbench = QuestionWorkbench(self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def test_valid_candidate(self):
        self.assertEqual(validate_candidate(candidate()), [])

    def test_approval_required_before_publish(self):
        with self.assertRaises(ValueError):
            self.workbench.publish(candidate())

    def test_review_approve_publish(self):
        reviewed = self.workbench.review(candidate())
        approved = self.workbench.approve(reviewed, "relecteur-test")
        path = self.workbench.publish(approved)
        payload = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(payload["question_count"], 1)
        self.assertNotIn("status", payload["questions"][0])

    def test_duplicate_id_rejected(self):
        reviewed = self.workbench.review(candidate())
        approved = self.workbench.approve(reviewed, "relecteur-test")
        self.workbench.publish(approved)
        with self.assertRaises(ValueError):
            self.workbench.review(candidate())

    def test_invalid_choices_rejected(self):
        item = candidate()
        item["choices"]["D"] = item["choices"]["C"]
        self.assertTrue(validate_candidate(item))


if __name__ == "__main__":
    unittest.main()
