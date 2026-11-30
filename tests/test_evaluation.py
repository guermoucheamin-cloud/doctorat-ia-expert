import unittest

from src.evaluation import calculate_score, performance_level


class EvaluationTests(unittest.TestCase):
    def test_perfect_score(self):
        self.assertEqual(calculate_score(20, 20), 20.0)

    def test_half_score(self):
        self.assertEqual(calculate_score(10, 20), 10.0)

    def test_invalid_total(self):
        with self.assertRaises(ValueError):
            calculate_score(0, 0)

    def test_correct_out_of_range(self):
        with self.assertRaises(ValueError):
            calculate_score(21, 20)

    def test_performance_level(self):
        self.assertEqual(performance_level(15), "Bon niveau")


if __name__ == "__main__":
    unittest.main()
