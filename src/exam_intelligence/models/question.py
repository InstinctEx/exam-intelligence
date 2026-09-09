from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, model_validator

from .source import SourceLocation

Difficulty = Literal["very_easy", "easy", "medium", "hard", "very_hard", "unknown"]
ClassificationSource = Literal["agent", "manual", "imported", "unknown"]


class Question(BaseModel):
    question_id: str
    exam_id: str
    question_number: str
    subquestion: str | None = None
    raw_text: str
    normalized_text: str | None = None
    topic: str = "unknown"
    pattern: str = "unknown"
    method: str | None = None
    difficulty: Difficulty = "unknown"
    marks: float | None = Field(default=None, ge=0)
    confidence: float = Field(default=0.0, ge=0, le=1)
    source: SourceLocation
    classification_source: ClassificationSource = "unknown"
    possible_patterns: list[str] = Field(default_factory=list)
    estimated_minutes: float | None = Field(default=None, gt=0)
    manual_fields: set[str] = Field(default_factory=set)

    @model_validator(mode="after")
    def preserve_manual_classification(self) -> Question:
        if self.classification_source == "manual":
            self.manual_fields.update({"topic", "pattern"})
        return self

    @property
    def label(self) -> str:
        suffix = self.subquestion or ""
        return f"Q{self.question_number}{suffix}"
