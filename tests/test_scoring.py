from conftest import make_question

from exam_intelligence.analysis.frequency import pattern_frequencies
from exam_intelligence.analysis.recency import calculate_recency
from exam_intelligence.analysis.scoring import score_patterns, weighted_score


def test_missing_components_renormalize_weights():
    assert weighted_score({"historical_frequency": 80, "mark_value": None}, {"historical_frequency": 0.5, "mark_value": 0.5}) == 80


def test_missing_marks_stay_missing_in_score(exams):
    questions = [make_question("a-1", "2025-a", "series", "series.geometric", marks=None)]
    scores = score_patterns(pattern_frequencies(exams, questions), questions, calculate_recency(exams, questions))
    assert scores[0].mark_value is None
    assert questions[0].marks is None


def test_mastery_feedback_reranks_remaining_study_need(exams):
    questions = [
        make_question("a-1", "2025-a", "taylor", "taylor.derivatives", marks=2),
        make_question("b-1", "2025-b", "series", "series.ratio_test", marks=2),
    ]
    frequencies = pattern_frequencies(exams, questions)
    recency = calculate_recency(exams, questions)
    scores = score_patterns(
        frequencies,
        questions,
        recency,
        topic_mastery={"taylor": 1.0, "series": 0.0},
    )
    assert scores[0].key == "series.ratio_test"
    taylor = next(item for item in scores if item.key == "taylor.derivatives")
    assert taylor.study_roi == 0
