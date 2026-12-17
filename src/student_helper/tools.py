"""Deterministic tools for the Student Helper agent.

This module defines the v1 baseline tools:
- course_schedule: look up course timings
- define_term: look up simple AI term definitions
- study_hours: calculate total study hours
"""

from __future__ import annotations

from typing import Any

from langchain.tools import tool

COURSE_SCHEDULES: dict[str, str] = {
    "python basics": "Monday and Wednesday, 6:00 PM - 7:30 PM",
    "ai fundamentals": "Tuesday and Thursday, 5:00 PM - 6:30 PM",
    "agentic ai": "Saturday, 10:00 AM - 12:00 PM",
}

COURSE_DISPLAY_NAMES: dict[str, str] = {
    "python basics": "Python Basics",
    "ai fundamentals": "AI Fundamentals",
    "agentic ai": "Agentic AI",
}

TERM_DEFINITIONS: dict[str, str] = {
    "agent": "An agent is an AI system that can use tools and steps to achieve a goal.",
    "llm": "An LLM is a large language model that predicts and generates text from input.",
    "prompt": "A prompt is the instruction or input you give an AI model.",
    "tool": "A tool is a function an agent can call to perform a specific task.",
}

TERM_DISPLAY_NAMES: dict[str, str] = {
    "agent": "agent",
    "llm": "llm",
    "prompt": "prompt",
    "tool": "tool",
}


def _normalize_text(value: str) -> str:
    """Normalize user-provided text for case-insensitive lookups."""
    return value.strip().casefold()


def _available_courses() -> str:
    """Return the display list of available courses."""
    return ", ".join(COURSE_DISPLAY_NAMES[key] for key in COURSE_SCHEDULES)


def _available_terms() -> str:
    """Return the display list of available terms."""
    return ", ".join(TERM_DISPLAY_NAMES[key] for key in TERM_DEFINITIONS)


def _is_valid_topics(value: Any) -> bool:
    """Check that topics is a positive integer (excluding bool)."""
    return isinstance(value, int) and not isinstance(value, bool) and value >= 1


def _is_valid_hours_per_topic(value: Any) -> bool:
    """Check that hours_per_topic is a positive number (excluding bool)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0


@tool
def course_schedule(course_name: str) -> str:
    """Look up the class schedule for a course by name."""
    if not isinstance(course_name, str) or not course_name.strip():
        return f"Please provide a course name. Available courses: {_available_courses()}."

    normalized = _normalize_text(course_name)
    schedule = COURSE_SCHEDULES.get(normalized)
    if schedule is None:
        return f"Course not found. Available courses: {_available_courses()}."

    course_display = COURSE_DISPLAY_NAMES[normalized]
    return f"{course_display}: {schedule}"


@tool
def define_term(term: str) -> str:
    """Define a common AI term in one simple sentence."""
    if not isinstance(term, str) or not term.strip():
        return f"Please provide a term to define. Available terms: {_available_terms()}."

    normalized = _normalize_text(term)
    definition = TERM_DEFINITIONS.get(normalized)
    if definition is None:
        return f"Term not found. Available terms: {_available_terms()}."

    return definition


@tool
def study_hours(topics: int, hours_per_topic: float) -> str:
    """Calculate total study hours from topics and hours per topic."""
    if not _is_valid_topics(topics) or not _is_valid_hours_per_topic(hours_per_topic):
        return (
            "Invalid input. Please provide topics as a positive integer "
            "and hours_per_topic as a positive number."
        )

    total_hours = topics * float(hours_per_topic)
    return (
        f"Topics: {topics}, Hours per topic: {float(hours_per_topic)}, "
        f"Total study hours: {total_hours}"
    )
