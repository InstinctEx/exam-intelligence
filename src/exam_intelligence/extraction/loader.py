from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from exam_intelligence.config import SUPPORTED_EXTENSIONS
from exam_intelligence.extraction.images import image_review_record
from exam_intelligence.extraction.text import ExtractionUnavailable, extract_text
from exam_intelligence.models import SourceRecord
from exam_intelligence.storage.cache import sha256_file, source_id_for
from exam_intelligence.storage.project import Project


@dataclass
class AddResult:
    new: int = 0
    changed: int = 0
    cached: int = 0
    needs_review: int = 0
    unsupported: int = 0
    errors: list[str] | None = None

    def __post_init__(self) -> None:
        self.errors = self.errors or []


def discover_files(path: Path) -> list[Path]:
    if path.is_file():
        return [path] if path.suffix.lower() in SUPPORTED_EXTENSIONS else []
    if not path.is_dir():
        raise FileNotFoundError(path)
    return sorted(
        candidate for candidate in path.rglob("*")
        if candidate.is_file() and candidate.suffix.lower() in SUPPORTED_EXTENSIONS
    )


def add_sources(project: Project, input_path: Path, source_type: str) -> AddResult:
    project.require()
    files = discover_files(input_path)
    existing = {source.file: source for source in project.sources()}
    result = AddResult()
    for path in files:
        resolved = path.resolve()
        digest = sha256_file(resolved)
        previous = existing.get(str(resolved))
        if previous and previous.sha256 == digest:
            result.cached += 1
            continue
        try:
            if resolved.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
                text, method, confidence, needs_review = image_review_record(resolved)
            elif resolved.suffix.lower() == ".json":
                text, method, confidence, needs_review = "", "structured_json", 1.0, False
            else:
                text, method, confidence, needs_review = extract_text(resolved)
        except (ExtractionUnavailable, OSError, ValueError) as exc:
            text, method, confidence, needs_review = "", "extraction_failed", 0.0, True
            result.errors.append(f"{resolved}: {exc}")
        source_id = previous.source_id if previous else source_id_for(resolved)
        cache_relative = Path("cache") / "text" / f"{source_id}.txt"
        (project.state / cache_relative).write_text(text, encoding="utf-8")
        stat = resolved.stat()
        record = SourceRecord(
            source_id=source_id,
            file=str(resolved),
            source_type=source_type,
            sha256=digest,
            size=stat.st_size,
            modified_ns=stat.st_mtime_ns,
            extraction_method=method,
            extracted_text_file=str(cache_relative),
            confidence=confidence,
            needs_review=needs_review,
        )
        existing[str(resolved)] = record
        if previous:
            result.changed += 1
        else:
            result.new += 1
        result.needs_review += int(needs_review)
    project.save_models("sources.json", sorted(existing.values(), key=lambda item: item.file))
    return result
