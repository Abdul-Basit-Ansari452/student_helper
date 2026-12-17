"""Unit tests for the StudyPlan Pydantic schema (Task 5)."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from student_helper.schemas import StudyPlan


def test_study_plan_valid_instance() -> None:
    plan = StudyPlan(
        topics=["Python basics", "Agents"],
        hours_per_topic=2.0,
        total_hours=4.0,
        tip="Study a little every day and practice with small examples.",
    )

    assert plan.topics == ["Python basics", "Agents"]
    assert plan.hours_per_topic == 2.0
    assert plan.total_hours == 4.0
    assert plan.tip == "Study a little every day and practice with small examples."


def test_study_plan_rejects_empty_topics() -> None:
    with pytest.raises(ValidationError):
        StudyPlan(
            topics=[],
            hours_per_topic=2.0,
            total_hours=0.0,
            tip="Keep sessions short.",
        )


def test_study_plan_rejects_non_positive_hours() -> None:
    with pytest.raises(ValidationError):
        StudyPlan(
            topics=["Python"],
            hours_per_topic=0,
            total_hours=0,
            tip="Stay consistent.",
        )

    with pytest.raises(ValidationError):
        StudyPlan(
            topics=["Python"],
            hours_per_topic=1.5,
            total_hours=-1.5,
            tip="Stay consistent.",
        )


def test_study_plan_rejects_mismatched_total_hours() -> None:
    with pytest.raises(ValidationError) as exc_info:
        StudyPlan(
            topics=["Python", "LangChain", "Agents"],
            hours_per_topic=2.0,
            total_hours=5.0,
            tip="Review your notes after each session.",
        )

    assert "total_hours must equal hours_per_topic * len(topics)" in str(exc_info.value)


