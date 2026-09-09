from __future__ import annotations

from collections import defaultdict
from statistics import mean

from exam_intelligence.analysis.difficulty import DIFFICULTY_MINUTES
from exam_intelligence.models import (
    Exam,
    FrequencyRecord,
    Question,
    ScoreBreakdown,
    StudyItem,
    StudyPlan,
)


def build_plan(
    exams: list[Exam],
    questions: list[Question],
    frequencies: list[FrequencyRecord],
    scores: list[ScoreBreakdown],
    *,
    target: float,
    max_grade: float = 10,
    hours: float | None = None,
    safety_margin: float = 0.30,
) -> StudyPlan:
    if target <= 0 or target > max_grade:
        raise ValueError(f"Target must be greater than 0 and no more than {max_grade:g}.")
    safety_target = min(max_grade, target * (1 + safety_margin))
    frequency_by_pattern = {item.key: item for item in frequencies}
    grouped: dict[str, list[Question]] = defaultdict(list)
    for question in questions:
        grouped[question.pattern].append(question)
    available_minutes = round(hours * 60) if hours is not None else None
    used_minutes = 0
    selected_coverage_low = 0.0
    selected_coverage_high = 0.0
    items: list[StudyItem] = []

    for score in sorted(scores, key=lambda item: (-item.study_roi, -item.sos_score)):
        members = grouped[score.key]
        if not members or score.key == "unknown":
            continue
        minutes = round(mean(item.estimated_minutes or DIFFICULTY_MINUTES[item.difficulty] for item in members))
        frequency = frequency_by_pattern[score.key]
        coverage_low, coverage_high = _historical_mark_coverage(
            exams, questions, members, max_grade
        )
        coverage = (coverage_low + coverage_high) / 2
        if available_minutes is not None and used_minutes + minutes > available_minutes:
            category = "only_if_time" if score.sos_score >= 45 else "skip_for_now"
        elif selected_coverage_low < safety_target:
            category = "must_know"
            used_minutes += minutes
            selected_coverage_low = min(max_grade, selected_coverage_low + coverage_low)
            selected_coverage_high = min(max_grade, selected_coverage_high + coverage_high)
        elif score.study_roi >= 55:
            category = "backup_points"
        elif score.sos_score >= 40:
            category = "only_if_time"
        else:
            category = "skip_for_now"
        rationale = [
            f"appeared in {frequency.variant_count}/{frequency.total_variants} variants ({frequency.variant_rate:.1f}% historical occurrence)",
            f"SOS {score.sos_score:.1f}; study ROI {score.study_roi:.1f}",
        ]
        if score.ease is not None:
            rationale.append(f"ease score {score.ease:.0f}/100")
        items.append(
            StudyItem(
                pattern=score.key,
                topic=members[0].topic,
                category=category,
                sos_score=score.sos_score,
                study_roi=score.study_roi,
                estimated_minutes=minutes,
                historical_coverage=round(coverage, 2),
                rationale=rationale,
            )
        )
    low = min(selected_coverage_low, max_grade)
    high = min(selected_coverage_high, max_grade)
    if high < target:
        warning = (
            "The available time does not reach the requested target even at the upper end of "
            "the historical coverage range. Add study time or reduce the target. Historical "
            "coverage is still a heuristic, not a prediction."
        )
    elif high < safety_target:
        warning = (
            "This selection may reach the requested target, but it does not reach the configured "
            "safety margin. Historical coverage is a prioritization heuristic, not a prediction."
        )
    else:
        warning = (
            "Historical coverage is a prioritization heuristic, not a prediction. "
            "The actual exam and mark allocation can differ."
        )
    return StudyPlan(
        target_grade=target,
        max_grade=max_grade,
        safety_target=round(safety_target, 2),
        available_hours=hours,
        estimated_coverage_low=round(low, 2),
        estimated_coverage_high=round(high, 2),
        items=items,
        warning=warning,
    )


def _historical_mark_coverage(
    exams: list[Exam],
    all_questions: list[Question],
    pattern_questions: list[Question],
    max_grade: float,
) -> tuple[float, float]:
    """Average historical marks per variant, with a range for unknown allocations."""
    variants = max(1, len(exams))
    known_total = sum(question.marks or 0 for question in pattern_questions)
    unknown_count = sum(question.marks is None for question in pattern_questions)
    if not unknown_count:
        value = known_total / variants
        return value, value

    questions_per_exam = len(all_questions) / variants if all_questions else 1
    exam_maxima = [exam.max_score for exam in exams if exam.max_score is not None]
    typical_max = mean(exam_maxima) if exam_maxima else max_grade
    equal_share_estimate = typical_max / max(1, questions_per_exam)
    low = (known_total + unknown_count * equal_share_estimate * 0.5) / variants
    high = (known_total + unknown_count * equal_share_estimate * 1.25) / variants
    return low, high
