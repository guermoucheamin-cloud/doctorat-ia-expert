import unittest
from src.study_plan import build_revision_plan, coverage_report


class StudyPlanTests(unittest.TestCase):
    def test_coverage(self):
        report = coverage_report([{"track": "ia", "topic": "SVM"},
                                  {"track": "ia", "topic": "SVM"},
                                  {"track": "ro", "topic": "Simplexe"}])
        self.assertEqual(report["total_questions"], 3)
        self.assertEqual(report["by_topic"]["SVM"], 2)

    def test_priority_order(self):
        plan = build_revision_plan({"SVM": {"correct": 1, "total": 4},
                                     "PCA": {"correct": 4, "total": 5}})
        self.assertEqual(plan[0]["topic"], "SVM")
        self.assertEqual(plan[0]["priority"], "élevée")

    def test_invalid_target(self):
        with self.assertRaises(ValueError):
            build_revision_plan({}, 0)


if __name__ == "__main__":
    unittest.main()
