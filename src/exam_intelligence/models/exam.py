from __future__ import annotations

from pydantic import BaseModel, Field


class Exam(BaseModel):
    exam_id: str
    course: str | None = None
    date: str | None = None
    sitting: str | None = None
    group: str | None = None
    max_score: float | None = Field(default=None, gt=0)
    source_id: str | None = None

    @property
    def sitting_key(self) -> str:
        parts = [self.course or "unknown-course", self.date or "unknown-date", self.sitting or "unknown-sitting"]
        return "|".join(parts)
