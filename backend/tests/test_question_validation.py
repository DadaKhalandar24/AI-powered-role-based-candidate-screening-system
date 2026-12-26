import unittest

from services.question_validation import validate_question_response


class TestQuestionValidation(unittest.TestCase):
    def test_accepts_valid_questions(self):
        payload = {
            "questions": [{
                "question": "Explain Python decorators.",
                "category": "Python",
                "difficulty": "medium",
            }]
        }

        result = validate_question_response(payload)

        self.assertEqual(len(result.questions), 1)

    def test_rejects_missing_questions(self):
        with self.assertRaises(ValueError):
            validate_question_response({})

    def test_rejects_invalid_difficulty(self):
        payload = {
            "questions": [{
                "question": "Explain Python decorators.",
                "category": "Python",
                "difficulty": "extreme",
            }]
        }

        with self.assertRaises(ValueError):
            validate_question_response(payload)

    def test_rejects_empty_question_list(self):
        with self.assertRaises(ValueError):
            validate_question_response({"questions": []})

    def test_rejects_too_many_questions(self):
        payload = {
            "questions": [
                {
                    "question": f"Explain Python concept number {i}.",
                    "category": "Python",
                    "difficulty": "easy",
                }
                for i in range(11)
            ]
        }

        with self.assertRaises(ValueError):
            validate_question_response(payload)
