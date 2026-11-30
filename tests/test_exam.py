import unittest
from src.exam import MockExam

def bank_of(size):
    return [{"id": f"q{i}", "topic": "Complexité", "prompt": f"Question {i}",
             "difficulty": "doctoral", "choices": {"A":"oui","B":"non"},
             "answer": "A", "explanation": "Justification."} for i in range(size)]

class MockExamTests(unittest.TestCase):
    def test_exam_hides_answers_and_grades(self):
        exam = MockExam(question_count=30, bank=bank_of(30), seed=7)
        questions = exam.public_questions()
        self.assertEqual(len(questions), 30)
        self.assertNotIn("answer", questions[0])
        for q in exam.questions:
            exam.submit(q["id"], "A")
        result = exam.grade()
        self.assertEqual(result["score_20"], 20.0)

    def test_rejects_exam_larger_than_bank(self):
        with self.assertRaises(ValueError):
            MockExam(question_count=60, bank=bank_of(30))

    def test_incomplete_exam_cannot_be_graded(self):
        exam = MockExam(question_count=30, bank=bank_of(30))
        with self.assertRaises(ValueError):
            exam.grade()

if __name__ == "__main__":
    unittest.main()
