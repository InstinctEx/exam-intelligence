from __future__ import annotations

from pydantic import BaseModel, Field


class PatternSourceLink(BaseModel):
    file: str
    pages: list[int] = Field(default_factory=list)
    source_type: str = "notes"


class PatternMetadata(BaseModel):
    id: str
    topic: str
    name: str
    recognition: str | None = None
    preferred_methods: list[str] = Field(default_factory=list)
    prerequisites: list[str] = Field(default_factory=list)
    why_method_works: str | None = None
    recipe: list[str] = Field(default_factory=list)
    common_traps: list[str] = Field(default_factory=list)
    solution_sources: list[PatternSourceLink] = Field(default_factory=list)
    multiple_solution_methods: list[str] = Field(default_factory=list)
    source: str = "built_in"


class DuplicateMatch(BaseModel):
    left_question_id: str
    right_question_id: str
    type: str
    similarity: float = Field(ge=0, le=1)
    pattern: str
