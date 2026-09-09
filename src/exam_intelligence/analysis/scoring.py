from __future__ import annotations

from collections import defaultdict
from statistics import mean

from exam_intelligence.analysis.difficulty import DIFFICULTY_EASE, DIFFICULTY_MINUTES
from exam_intelligence.models import FrequencyRecord, Question, ScoreBreakdown

DEFAULT_WEIGHTS = {
    "historical_frequency": 0.30,
    "recent_frequency": 0.10,
    "ease": 0.20,
    "mark_value": 0.15,
    "pattern_reuse": 0.10,
    "student_mastery": 0.15,
}


def score_patterns(
    frequencies: list[FrequencyRecord],
    questions: list[Question],
    recency: dict[str, dict[str, object]],
    *,
    weights: dict[str, float] | None = None,
    topic_mastery: dict[str, float] | None = None,
) -> list[ScoreBreakdown]:
    grouped: dict[str, list[Question]] = defaultdict(list)
    for question in questions:
        grouped[question.pattern].append(question)
    max_marks = max((question.marks or 0 for question in questions), default=0)
    max_reuse = max((record.question_count for record in frequencies), default=1)
    mastery = topic_mastery or {}
    actual_weights = weights or DEFAULT_WEIGHTS
    scores: list[ScoreBreakdown] = []

    for frequency in frequencies:
        members = grouped[frequency.key]
        ease_values = [DIFFICULTY_EASE[item.difficulty] for item in members]
        known_ease = [value for value in ease_values if value is not None]
        mark_values = [item.marks for item in members if item.marks is not None]
        topic = members[0].topic if members else "unknown"
        components: dict[str, float | None] = {
            "historical_frequency": frequency.variant_rate,
            "recent_frequency": float(recency.get(frequency.key, {}).get("last_5_variants_rate", 0)),
            "ease": mean(known_ease) if known_ease else None,
            "mark_value": 100 * mean(mark_values) / max_marks if mark_values and max_marks else None,
            "pattern_reuse": 100 * frequency.question_count / max_reuse if max_reuse else 0,
            # This component measures remaining study need, so mastered topics rerank downward.
            "student_mastery": 100 * (1 - mastery[topic]) if topic in mastery else None,
        }
        sos = weighted_score(components, actual_weights)
        coverage = _coverage_score(components)
        minutes = mean(
            item.estimated_minutes or DIFFICULTY_MINUTES[item.difficulty] for item in members
        ) if members else 75
        known = mastery.get(topic, 0.0)
        effort = max(10.0, minutes * (1 - 0.5 * known))
        raw_roi = coverage * (1 - known) / effort
        scores.append(
            ScoreBreakdown(
                key=frequency.key,
                **components,
                sos_score=round(sos, 2),
                study_roi=round(raw_roi, 4),
            )
        )
    max_roi = max((score.study_roi for score in scores), default=0)
    for score in scores:
        score.study_roi = round(100 * score.study_roi / max_roi, 2) if max_roi else 0
    return sorted(scores, key=lambda item: (-item.sos_score, -item.study_roi, item.key))


def weighted_score(components: dict[str, float | None], weights: dict[str, float]) -> float:
    available = {name: value for name, value in components.items() if value is not None and name in weights}
    total_weight = sum(weights[name] for name in available)
    if not total_weight:
        return 0.0
    return sum(float(value) * weights[name] / total_weight for name, value in available.items())


def _coverage_score(components: dict[str, float | None]) -> float:
    chosen = {
        "historical_frequency": components["historical_frequency"],
        "mark_value": components["mark_value"],
        "pattern_reuse": components["pattern_reuse"],
    }
    return weighted_score(chosen, {"historical_frequency": 0.5, "mark_value": 0.25, "pattern_reuse": 0.25})
