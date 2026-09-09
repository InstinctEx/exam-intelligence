#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

from exam_intelligence.analysis.pipeline import analyze_project
from exam_intelligence.models import Exam, PatternMetadata, Question
from exam_intelligence.reporting import write_json_report, write_markdown_report
from exam_intelligence.storage.project import Project


def main() -> int:
    parser = argparse.ArgumentParser(description="Import a classified dataset and generate reports.")
    parser.add_argument("dataset", type=Path)
    parser.add_argument("project", type=Path)
    args = parser.parse_args()
    project = Project(args.project)
    project.initialize()
    payload = json.loads(args.dataset.read_text(encoding="utf-8"))
    project.upsert_exams([Exam.model_validate(value) for value in payload.get("exams", [])])
    project.upsert_questions([Question.model_validate(value) for value in payload.get("questions", [])])
    if payload.get("patterns"):
        patterns = {item.id: item for item in project.patterns()}
        patterns.update({item.id: item for item in [PatternMetadata.model_validate(value) for value in payload["patterns"]]})
        project.save_models("patterns.json", sorted(patterns.values(), key=lambda item: item.id))
    report = analyze_project(project)
    write_json_report(project, report)
    write_markdown_report(project, report)
    print(project.state / "reports" / "report.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
