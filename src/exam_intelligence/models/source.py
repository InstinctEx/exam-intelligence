from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

SourceType = Literal["exam", "solution", "notes", "book", "other"]


class SourceLocation(BaseModel):
    file: str
    page: int | None = Field(default=None, ge=1)


class SourceRecord(BaseModel):
    source_id: str
    file: str
    source_type: SourceType
    sha256: str
    size: int = Field(ge=0)
    modified_ns: int = Field(ge=0)
    extraction_method: str | None = None
    extracted_text_file: str | None = None
    confidence: float = Field(default=1.0, ge=0, le=1)
    needs_review: bool = False
    processed_at: str = Field(
        default_factory=lambda: datetime.now(UTC).isoformat()
    )

    @property
    def path(self) -> Path:
        return Path(self.file)
