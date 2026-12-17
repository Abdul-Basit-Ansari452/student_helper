"""Unit tests for deterministic Student Helper tools (Task 4)."""

from __future__ import annotations

from student_helper.tools import course_schedule, define_term, study_hours


INVALID_STUDY_HOURS_MESSAGE = (
    "Invalid input. Please provide topics as a positive integer "
    "and hours_per_topic as a positive number."
)


def test_course_schedule_valid_case_insensitive_match() -> None:
    result = course_schedule.invoke({"course_name": " python basics "})
    assert result == "Python Basics: Monday and Wednesday, 6:00 PM - 7:30 PM"


def test_course_schedule_unknown_course_fallback() -> None:
    result = course_schedule.invoke({"course_name": "unknown"})
    assert result == (
        "Course not found. Available courses: Python Basics, AI Fundamentals, Agentic AI."
    )


def test_course_schedule_empty_whitespace_fallback() -> None:
    result = course_schedule.invoke({"course_name": "   "})
    assert result == (
        "Please provide a course name. Available courses: "
        "Python Basics, AI Fundamentals, Agentic AI."
    )


def test_define_term_valid_case_insensitive_match() -> None:
    result = define_term.invoke({"term": "LLM"})
    assert result == "An LLM is a large language model that predicts and generates text from input."


def test_define_term_unknown_term_fallback() -> None:
    result = define_term.invoke({"term": "neural network"})
    assert result == "Term not found. Available terms: agent, llm, prompt, tool."


def test_define_term_empty_whitespace_fallback() -> None:
    result = define_term.invoke({"term": ""})
    assert result == "Please provide a term to define. Available terms: agent, llm, prompt, tool."


def test_study_hours_valid_calculation_int_and_float() -> None:
    result_int_hours = study_hours.invoke({"topics": 3, "hours_per_topic": 2})
    result_float_hours = study_hours.invoke({"topics": 2, "hours_per_topic": 1.5})

    assert result_int_hours == "Topics: 3, Hours per topic: 2.0, Total study hours: 6.0"
    assert result_float_hours == "Topics: 2, Hours per topic: 1.5, Total study hours: 3.0"


def test_study_hours_invalid_inputs_return_fallback() -> None:
    invalid_cases = [
        {"topics": 0, "hours_per_topic": 2},
        {"topics": -1, "hours_per_topic": 2},
        {"topics": 2, "hours_per_topic": 0},
        {"topics": 2, "hours_per_topic": -1.5},
    ]

    for case in invalid_cases:
        assert study_hours.invoke(case) == INVALID_STUDY_HOURS_MESSAGE
