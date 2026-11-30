import unittest
from src.adaptive_engine import AdaptiveQuiz

SAMPLE = [
    {"id": "q1", "topic": "PCA", "prompt": "Question 1", "difficulty": "intermédiaire",
     "choices": {"A": "x", "B": "y"}, "answer": "A", "explanation": "Parce que A."},
    {"id": "q2", "topic": "SVM", "prompt": "Question 2", "difficulty": "intermédiaire",
     "choices": {"A": "x", "B": "y"}, "answer": "B", "explanation": "Parce que B."},
    {"id": "q3", "topic": "PCA", "prompt": "Question 3", "difficulty": "avancé",
     "choices": {"A": "x", "B": "y"}, "answer": "A", "explanation": "Justification."},
]

class AdaptiveQuizTests(unittest.TestCase):
    def test_answer_and_report(self):
        quiz = AdaptiveQuiz(question_count=2, bank=SAMPLE, seed=2)
        q = quiz.next_question()
        self.assertNotIn("answer", q)
        result = quiz.submit_answer("A" if quiz.current["answer"] == "A" else "B")
        self.assertTrue(result["correct"])
        self.assertEqual(quiz.report()["score_20"], 20.0)

    def test_no_repetition(self):
        quiz = AdaptiveQuiz(question_count=3, bank=SAMPLE, seed=1)
        seen = set()
        for _ in range(3):
            q = quiz.next_question()
            seen.add(q["id"])
            quiz.submit_answer(quiz.current["answer"])
        self.assertEqual(len(seen), 3)
        self.assertTrue(quiz.finished)

    def test_cannot_skip_active_question(self):
        quiz = AdaptiveQuiz(question_count=2, bank=SAMPLE)
        quiz.next_question()
        with self.assertRaises(RuntimeError):
            quiz.next_question()

    def test_empty_question_count_rejected(self):
        with self.assertRaises(ValueError):
            AdaptiveQuiz(question_count=0, bank=SAMPLE)

if __name__ == "__main__":
    unittest.main()
