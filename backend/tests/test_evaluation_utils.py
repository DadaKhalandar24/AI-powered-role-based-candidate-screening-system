import unittest

from services.evaluation_utils import (
    fallback_evaluation,
    normalize_evaluation,
)


class TestEvaluationUtils(unittest.TestCase):
    def test_valid_evaluation(self):
        result = normalize_evaluation(
            {"feedback": "Excellent answer", "score": 9},
            "Detailed technical answer",
        )
        self.assertEqual(result["score"], 9)
        self.assertEqual(result["feedback"], "Excellent answer")

    def test_numeric_string_score(self):
        result = normalize_evaluation(
            {"feedback": "Good answer", "score": "8"},
            "Technical answer",
        )
        self.assertEqual(result["score"], 8)

    def test_float_score(self):
        result = normalize_evaluation(
            {"feedback": "Good answer", "score": 7.6},
            "Technical answer",
        )
        self.assertEqual(result["score"], 8)

    def test_score_above_range(self):
        answer = "Technical answer"
        result = normalize_evaluation(
            {"feedback": "Good", "score": 15},
            answer,
        )
        self.assertEqual(result, fallback_evaluation(answer))

    def test_negative_score(self):
        answer = "Technical answer"
        result = normalize_evaluation(
            {"feedback": "Good", "score": -2},
            answer,
        )
        self.assertEqual(result, fallback_evaluation(answer))

    def test_non_numeric_score(self):
        answer = "Technical answer"
        result = normalize_evaluation(
            {"feedback": "Good", "score": "excellent"},
            answer,
        )
        self.assertEqual(result, fallback_evaluation(answer))

    def test_missing_feedback(self):
        answer = "Technical answer"
        result = normalize_evaluation({"score": 8}, answer)
        self.assertEqual(result, fallback_evaluation(answer))

    def test_missing_result(self):
        answer = "Technical answer"
        result = normalize_evaluation(None, answer)
        self.assertEqual(result, fallback_evaluation(answer))


if __name__ == "__main__":
    unittest.main()
