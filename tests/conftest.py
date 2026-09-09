from __future__ import annotations

from pathlib import Path

import pytest

from exam_intelligence.models import Exam, Question, SourceLocation


@pytest.fixture
def exams() -> list[Exam]:
    return [
        Exam(exam_id="2025-a", course="Math", date="2025", sitting="regular", group="A", max_score=10),
        Exam(exam_id="2025-b", course="Math", date="2025", sitting="regular", group="B", max_score=10),
        Exam(exam_id="2026-a", course="Math", date="2026", sitting="regular", group="A", max_score=10),
    ]


def make_question(
    question_id: str,
    exam_id: str,
    topic: str,
    pattern: str,
    *,
    text: str | None = None,
    marks: float | None = None,
    difficulty: str = "easy",
) -> Question:
    return Question(
        question_id=question_id,
        exam_id=exam_id,
        question_number=question_id.rsplit("-", 1)[-1],
        raw_text=text or question_id,
        topic=topic,
        pattern=pattern,
        difficulty=difficulty,
        marks=marks,
        confidence=0.9,
        classification_source="agent",
        source=SourceLocation(file="synthetic.pdf", page=1),
    )


@pytest.fixture
def temp_source(tmp_path: Path) -> Path:
    path = tmp_path / "exam.txt"
    path.write_text("Question 1: integrate x^2", encoding="utf-8")
    return path
