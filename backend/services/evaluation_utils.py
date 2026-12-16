import math


def fallback_evaluation(answer: str) -> dict:
    """Generate a deterministic fallback evaluation."""
    answer_length = len((answer or "").strip())
    score = min(9, max(4, answer_length // 15 + 4))

    feedback = (
        "Good response demonstrating your understanding."
        if score >= 7
        else "Acceptable response. Try providing more depth "
        "or specific examples."
    )

    return {
        "feedback": feedback,
        "score": score,
    }


def normalize_evaluation(result: dict, answer: str) -> dict:
    """Validate and normalize an AI-generated evaluation."""
    if not isinstance(result, dict):
        return fallback_evaluation(answer)

    score = result.get("score")

    if isinstance(score, bool):
        return fallback_evaluation(answer)

    try:
        numeric_score = float(score)
    except (TypeError, ValueError):
        return fallback_evaluation(answer)

    if not math.isfinite(numeric_score) or not 1 <= numeric_score <= 10:
        return fallback_evaluation(answer)

    feedback = result.get("feedback")
    if not isinstance(feedback, str) or not feedback.strip():
        return fallback_evaluation(answer)

    return {
        "feedback": feedback.strip(),
        "score": round(numeric_score),
    }
