import json
from pathlib import Path

from exam_intelligence.analysis.pipeline import analyze_project
from exam_intelligence.models import Exam, Question
from exam_intelligence.reporting import write_json_report, write_markdown_report
from exam_intelligence.storage.project import Project


def test_synthetic_pipeline_generates_reports(tmp_path):
    fixture = Path(__file__).parents[1] / "examples" / "mathematics" / "classified-dataset.json"
    payload = json.loads(fixture.read_text(encoding="utf-8"))
    project = Project(tmp_path)
    project.initialize()
    project.upsert_exams([Exam.model_validate(value) for value in payload["exams"]])
    project.upsert_questions([Question.model_validate(value) for value in payload["questions"]])
    report = analyze_project(project, target=5, hours=6)
    markdown = write_markdown_report(project, report)
    machine = write_json_report(project, report)
    top = report.pattern_frequencies[0]
    assert top.key == "series.polynomial_over_exponential.ratio_test"
    assert top.variant_count == 4
    assert report.plan is not None
    assert markdown.exists() and machine.exists()
    assert "Historical frequency is not a prediction probability" in markdown.read_text(encoding="utf-8")
