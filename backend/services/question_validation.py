from pydantic import BaseModel, Field, ValidationError


class InterviewQuestion(BaseModel):
    question: str = Field(min_length=10, max_length=2000)
    category: str = Field(min_length=1, max_length=100)
    difficulty: str = Field(pattern="^(easy|medium|hard)$")


class InterviewQuestionResponse(BaseModel):
    questions: list[InterviewQuestion] = Field(min_length=1, max_length=10)


def validate_question_response(payload):
    """Validate structured questions returned by an LLM."""
    if not isinstance(payload, dict):
        raise ValueError("Expected a JSON object")

    try:
        result = InterviewQuestionResponse.model_validate(payload)
    except ValidationError as exc:
        raise ValueError("Invalid interview question response") from exc

    for question in result.questions:
        if not question.question.strip():
            raise ValueError("Question cannot be empty")

    return result
