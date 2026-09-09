from __future__ import annotations

from datetime import UTC, datetime

from exam_intelligence.analysis.duplicates import find_duplicates
from exam_intelligence.analysis.frequency import pattern_frequencies, topic_frequencies
from exam_intelligence.analysis.pass_plan import build_plan
from exam_intelligence.analysis.recency import calculate_recency
from exam_intelligence.analysis.scoring import score_patterns
from exam_intelligence.models import AnalysisReport
from exam_intelligence.storage.project import Project


def analyze_project(
    project: Project,
    *,
    target: float | None = None,
    hours: float | None = None,
) -> AnalysisReport:
    exams = project.exams()
    questions = project.questions()
    config = project.config()
    profile = project.read_json("profile.json", {})
    topics = topic_frequencies(exams, questions)
    patterns = pattern_frequencies(exams, questions)
    recency = calculate_recency(exams, questions)
    scores = score_patterns(
        patterns,
        questions,
        recency,
        weights=config.get("weights"),
        topic_mastery=profile.get("topic_mastery", {}),
    )
    selected_target = target if target is not None else profile.get("target_grade")
    plan = None
    if selected_target is not None and exams and questions:
        plan = build_plan(
            exams,
            questions,
            patterns,
            scores,
            target=float(selected_target),
            max_grade=float(profile.get("max_grade", 10)),
            hours=hours if hours is not None else profile.get("available_hours"),
            safety_margin=float(config.get("safety_margin", 0.30)),
        )
    sittings = {exam.sitting_key for exam in exams}
    years = sorted({exam.date for exam in exams if exam.date})
    report = AnalysisReport(
        generated_at=datetime.now(UTC).isoformat(),
        dataset={
            "exam_variants": len(exams),
            "sittings": len(sittings),
            "subquestions": len(questions),
            "years": years,
            "sources": len(project.sources()),
            "needs_review": sum(question.confidence < 0.7 for question in questions),
        },
        topic_frequencies=topics,
        pattern_frequencies=patterns,
        recency=recency,
        scores=scores,
        duplicates=[match.model_dump(mode="json") for match in find_duplicates(questions)],
        plan=plan,
    )
    project.write_json("stats.json", report.model_dump(mode="json"))
    return report
