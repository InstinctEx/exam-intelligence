from conftest import make_question

from exam_intelligence.analysis.recency import calculate_recency


def test_recency_reports_variant_sitting_and_year_distance(exams):
    questions = [
        make_question("a-1", "2025-a", "series", "series.geometric"),
        make_question("b-1", "2025-b", "series", "series.geometric"),
    ]
    result = calculate_recency(exams, questions)["series.geometric"]
    assert result["variants_since_last_appearance"] == 1
    assert result["sittings_since_last_appearance"] == 1
    assert result["years_since_last_appearance"] == 1
