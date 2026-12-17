"""Deterministic tests for domain-grounding prompt guardrails (Task 13)."""

from __future__ import annotations

from student_helper.prompts import SYSTEM_PROMPT


def test_system_prompt_defines_student_helper_domain_scope() -> None:
    prompt = SYSTEM_PROMPT.lower()
    assert "student helper domain only" in prompt
    assert "course schedules" in prompt
    assert "ai term definitions" in prompt
    assert "study-hour estimates" in prompt
    assert "study plans" in prompt


def test_system_prompt_requires_tool_grounded_answers() -> None:
    prompt = SYSTEM_PROMPT.lower()
    assert "use `course_schedule` for course timing questions" in prompt
    assert "use `define_term` for ai term definitions" in prompt
    assert "use `study_hours` for study-hour estimates" in prompt
    assert "do not guess or hallucinate" in prompt


def test_system_prompt_requires_polite_no_knowledge_refusal_and_redirection() -> None:
    prompt = SYSTEM_PROMPT.lower()
    assert "politely say you do not have that knowledge/record" in prompt
    assert "out-of-domain or unknown question" in prompt
    assert "suggest what you can help with" in prompt
    assert "course schedules, ai term definitions, study-hour estimates, and study plans" in prompt
