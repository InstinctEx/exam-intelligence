from __future__ import annotations

import json
from pathlib import Path
from typing import Any, TypeVar

from pydantic import BaseModel, TypeAdapter, ValidationError

from exam_intelligence.analysis.taxonomy import starter_patterns
from exam_intelligence.config import STATE_DIR_NAME
from exam_intelligence.models import Exam, PatternMetadata, Question, SourceRecord
from exam_intelligence.storage.migrations import CURRENT_SCHEMA_VERSION, migrate_config

T = TypeVar("T", bound=BaseModel)

DEFAULT_WEIGHTS = {
    "historical_frequency": 0.30,
    "recent_frequency": 0.10,
    "ease": 0.20,
    "mark_value": 0.15,
    "pattern_reuse": 0.10,
    "student_mastery": 0.15,
}


class ProjectError(RuntimeError):
    """Raised for missing, corrupt, or incompatible local project state."""


class Project:
    def __init__(self, root: Path | None = None) -> None:
        self.root = (root or Path.cwd()).resolve()
        self.state = self.root / STATE_DIR_NAME

    @property
    def exists(self) -> bool:
        return (self.state / "config.json").exists()

    def require(self) -> None:
        if not self.exists:
            raise ProjectError(
                f"No exam-intelligence project at {self.root}. Run 'exam-intelligence init'."
            )

    def initialize(self, *, force: bool = False) -> bool:
        if self.exists and not force:
            return False
        self.state.mkdir(parents=True, exist_ok=True)
        (self.state / "cache" / "text").mkdir(parents=True, exist_ok=True)
        (self.state / "reports").mkdir(parents=True, exist_ok=True)
        config = {
            "schema_version": CURRENT_SCHEMA_VERSION,
            "course": None,
            "taxonomy": "mathematics",
            "weights": DEFAULT_WEIGHTS,
            "safety_margin": 0.30,
        }
        self.write_json("config.json", config)
        self.write_json("manifest.json", {"schema_version": CURRENT_SCHEMA_VERSION})
        self.save_models("sources.json", [])
        self.save_models("exams.json", [])
        self.save_models("questions.json", [])
        self.save_models("patterns.json", starter_patterns())
        self.write_json("stats.json", {})
        self.write_json(
            "profile.json",
            {"target_grade": 5, "max_grade": 10, "available_hours": None, "topic_mastery": {}, "inferred": {}},
        )
        return True

    def read_json(self, name: str, default: Any = None) -> Any:
        self.require()
        path = self.state / name
        if not path.exists():
            return default
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ProjectError(f"Corrupt JSON in {path}: {exc}") from exc

    def write_json(self, name: str, value: Any) -> None:
        path = self.state / name
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(path.suffix + ".tmp")
        temporary.write_text(
            json.dumps(value, indent=2, ensure_ascii=False, sort_keys=False) + "\n",
            encoding="utf-8",
        )
        temporary.replace(path)

    def load_models(self, name: str, model: type[T]) -> list[T]:
        raw = self.read_json(name, [])
        try:
            return TypeAdapter(list[model]).validate_python(raw)
        except ValidationError as exc:
            raise ProjectError(f"Validation failed for {self.state / name}:\n{exc}") from exc

    def save_models(self, name: str, models: list[BaseModel] | list[dict[str, Any]]) -> None:
        values = [item.model_dump(mode="json") if isinstance(item, BaseModel) else item for item in models]
        self.write_json(name, values)

    def config(self) -> dict[str, Any]:
        return migrate_config(self.read_json("config.json"))

    def sources(self) -> list[SourceRecord]:
        return self.load_models("sources.json", SourceRecord)

    def exams(self) -> list[Exam]:
        return self.load_models("exams.json", Exam)

    def questions(self) -> list[Question]:
        return self.load_models("questions.json", Question)

    def patterns(self) -> list[PatternMetadata]:
        return self.load_models("patterns.json", PatternMetadata)

    def upsert_questions(self, incoming: list[Question], *, preserve_manual: bool = True) -> tuple[int, int]:
        existing = {question.question_id: question for question in self.questions()}
        added = updated = 0
        for question in incoming:
            previous = existing.get(question.question_id)
            if previous is None:
                existing[question.question_id] = question
                added += 1
                continue
            if preserve_manual and previous.classification_source == "manual":
                data = question.model_dump()
                for field in previous.manual_fields or {"topic", "pattern"}:
                    data[field] = getattr(previous, field)
                data["classification_source"] = "manual"
                data["manual_fields"] = previous.manual_fields
                question = Question.model_validate(data)
            existing[question.question_id] = question
            updated += 1
        self.save_models("questions.json", sorted(existing.values(), key=lambda value: value.question_id))
        return added, updated

    def upsert_exams(self, incoming: list[Exam]) -> tuple[int, int]:
        existing = {exam.exam_id: exam for exam in self.exams()}
        added = updated = 0
        for exam in incoming:
            if exam.exam_id in existing:
                updated += 1
            else:
                added += 1
            existing[exam.exam_id] = exam
        self.save_models("exams.json", sorted(existing.values(), key=lambda value: value.exam_id))
        return added, updated


def find_project(start: Path | None = None) -> Project:
    current = (start or Path.cwd()).resolve()
    for candidate in [current, *current.parents]:
        project = Project(candidate)
        if project.exists:
            return project
    return Project(current)
