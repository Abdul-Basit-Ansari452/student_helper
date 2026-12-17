"""Pydantic schemas for structured Student Helper outputs."""

from __future__ import annotations

import math

from pydantic import BaseModel, ConfigDict, Field, model_validator


class StudyPlan(BaseModel):
    """Structured study plan output for the v1 baseline."""

    model_config = ConfigDict(strict=False)

    topics: list[str] = Field(..., min_length=1, description="Study topic names.")
    hours_per_topic: float = Field(..., gt=0, description="Planned hours per topic.")
    total_hours: float = Field(..., gt=0, description="Total planned study hours.")
    tip: str = Field(..., min_length=1, description="Short beginner-friendly study tip.")

    @model_validator(mode="after")
    def validate_total_hours(self) -> "StudyPlan":
        """Ensure total_hours matches hours_per_topic * number of topics."""
        expected_total = self.hours_per_topic * len(self.topics)
        if not math.isclose(self.total_hours, expected_total, rel_tol=1e-9, abs_tol=1e-9):
            raise ValueError(
                "total_hours must equal hours_per_topic * len(topics) "
                f"({self.hours_per_topic} * {len(self.topics)} = {expected_total})."
            )
        return self
