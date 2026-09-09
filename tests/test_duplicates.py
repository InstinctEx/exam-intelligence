from conftest import make_question

from exam_intelligence.analysis.duplicates import find_duplicates


def test_near_exact_math_reuse_uses_structure():
    questions = [
        make_question("a-1", "2025-a", "series", "series.telescoping.partial_fractions", text="1/[n(n+1)]"),
        make_question("b-1", "2025-b", "series", "series.telescoping.partial_fractions", text="1/[(n+1)(n+2)]"),
    ]
    matches = find_duplicates(questions)
    assert len(matches) == 1
    assert matches[0].pattern == "series.telescoping.partial_fractions"
    assert 0 <= matches[0].similarity <= 1


def test_different_patterns_are_not_duplicates():
    questions = [
        make_question("a-1", "2025-a", "series", "series.geometric", text="sum 2^-n"),
        make_question("b-1", "2025-b", "series", "series.p_series", text="sum 1/n^2"),
    ]
    assert find_duplicates(questions) == []
