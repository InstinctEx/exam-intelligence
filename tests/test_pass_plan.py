from conftest import make_question

from exam_intelligence.analysis.frequency import pattern_frequencies
from exam_intelligence.analysis.pass_plan import build_plan
from exam_intelligence.analysis.recency import calculate_recency
from exam_intelligence.analysis.scoring import score_patterns


def test_plan_adds_safety_margin_and_preserves_uncertainty(exams):
    questions = [
        make_question("a-1", "2025-a", "series", "series.geometric", marks=None),
        make_question("b-1", "2025-b", "integral", "integral.basic_power", marks=None),
        make_question("c-1", "2026-a", "taylor", "taylor.derivatives", marks=None),
    ]
    frequencies = pattern_frequencies(exams, questions)
    scores = score_patterns(frequencies, questions, calculate_recency(exams, questions))
    plan = build_plan(exams, questions, frequencies, scores, target=5, hours=4)
    assert plan.safety_target == 6.5
    assert plan.estimated_coverage_high >= plan.estimated_coverage_low
    assert "not a prediction" in plan.warning


def test_time_limit_moves_long_items_out_of_must_know(exams):
    questions = [make_question("a-1", "2025-a", "power_series", "power_series.interval", difficulty="very_hard")]
    frequencies = pattern_frequencies(exams, questions)
    scores = score_patterns(frequencies, questions, calculate_recency(exams, questions))
    plan = build_plan(exams, questions, frequencies, scores, target=5, hours=0.5)
    assert plan.items[0].category in {"only_if_time", "skip_for_now"}
