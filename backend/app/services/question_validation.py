"""Shared eligibility rules for questions used in practice tests."""

from app.models import Question


def valid_questions(questions: list[Question]) -> list[Question]:
    """Return questions whose stored options form a valid single-answer MCQ."""
    return [
        question for question in questions
        if {option.option_key for option in question.options} in (
            {"A", "B", "C", "D"},
            {"A", "B", "C", "D", "E"},
        )
        and len(question.options) in (4, 5)
        and all(option.option_text.strip() for option in question.options)
        and sum(option.is_correct for option in question.options) == 1
    ]
