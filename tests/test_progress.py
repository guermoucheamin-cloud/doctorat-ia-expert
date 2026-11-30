import tempfile
import unittest
from pathlib import Path
from src.progress import ProgressStore

class ProgressStoreTests(unittest.TestCase):
    def test_persists_answers_and_diagnostics(self):
        with tempfile.TemporaryDirectory() as folder:
            store = ProgressStore(Path(folder) / "progress.db")
            store.start_session("session-1", "ia")
            store.record_answer("session-1", {
                "id": "q1", "topic": "PCA", "difficulty": "avancé",
                "choice": "A", "expected": "A", "correct": True
            })
            store.finish_session("session-1")
            sessions = store.sessions()
            self.assertEqual(sessions[0]["correct_count"], 1)
            self.assertEqual(sessions[0]["score"], 20.0)
            self.assertEqual(store.topic_diagnostics("ia")[0]["topic"], "PCA")

    def test_exports_json_and_csv(self):
        with tempfile.TemporaryDirectory() as folder:
            store = ProgressStore(Path(folder) / "progress.db")
            store.start_session("s2", "ro")
            store.record_answer("s2", {"id":"r1","topic":"Simplexe","difficulty":"doctoral",
                "choice":"B","expected":"A","correct":False})
            self.assertTrue(Path(store.export_json(Path(folder) / "report.json")).exists())
            self.assertTrue(Path(store.export_csv(Path(folder) / "report.csv")).exists())

if __name__ == "__main__":
    unittest.main()
