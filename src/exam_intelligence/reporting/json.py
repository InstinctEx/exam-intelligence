from __future__ import annotations

from pathlib import Path

from exam_intelligence.models import AnalysisReport
from exam_intelligence.storage.project import Project


def write_json_report(project: Project, report: AnalysisReport, destination: Path | None = None) -> Path:
    output = destination or project.state / "reports" / "report.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    project_data = report.model_dump(mode="json")
    if output.is_relative_to(project.state):
        project.write_json(str(output.relative_to(project.state)), project_data)
    else:
        import json

        output.write_text(json.dumps(project_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return output
