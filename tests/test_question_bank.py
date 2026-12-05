import unittest
from src.question_bank import load_bank, filter_questions


class QuestionBankTests(unittest.TestCase):
    def test_load_each_track(self):
        self.assertEqual(len(load_bank("ia")), 112)
        self.assertEqual(len(load_bank("ro")), 112)
        self.assertEqual(len(load_bank("communes")), 110)

    def test_load_all(self):
        self.assertEqual(len(load_bank("all")), 334)

    def test_filter_by_topic(self):
        bank = load_bank("ia")
        self.assertTrue(all("svm" in q["topic"].casefold()
                            for q in filter_questions(bank, topic="SVM")))

    def test_unknown_track(self):
        with self.assertRaises(ValueError):
            load_bank("physique")


if __name__ == "__main__":
    unittest.main()
