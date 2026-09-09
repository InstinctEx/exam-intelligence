from conftest import make_question

from exam_intelligence.analysis.frequency import topic_frequencies


def test_variant_frequency_uses_exams_as_denominator(exams):
    questions = [
        make_question("a-1", "2025-a", "taylor", "taylor.derivatives"),
        make_question("b-1", "2025-b", "taylor", "taylor.derivatives"),
        make_question("c-1", "2026-a", "series", "series.geometric"),
    ]
    taylor = next(item for item in topic_frequencies(exams, questions) if item.key == "taylor")
    assert taylor.variant_count == 2
    assert taylor.total_variants == 3
    assert taylor.variant_rate == 66.6667


def test_multiple_questions_count_once_per_exam(exams):
    questions = [make_question(f"a-{index}", "2025-a", "integral", "integral.basic_power") for index in range(3)]
    integral = topic_frequencies(exams, questions)[0]
    assert integral.variant_count == 1
    assert integral.question_count == 3


def test_groups_are_variants_but_share_a_sitting(exams):
    questions = [
        make_question("a-1", "2025-a", "series", "series.geometric"),
        make_question("b-1", "2025-b", "series", "series.geometric"),
    ]
    series = topic_frequencies(exams, questions)[0]
    assert series.variant_count == 2
    assert series.total_variants == 3
    assert series.sitting_count == 1
    assert series.total_sittings == 2
