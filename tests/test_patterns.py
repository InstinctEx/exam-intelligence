import pytest

from exam_intelligence.extraction.normalization import suggest_math_pattern


@pytest.mark.parametrize("text", ["n^2 / 2^n", "n^5 / 3^n", "n^8 / e^n", "n^2 e^-n"])
def test_polynomial_over_exponential_normalizes_to_ratio_test(text):
    assert suggest_math_pattern(text) == "series.polynomial_over_exponential.ratio_test"


@pytest.mark.parametrize("text", ["1/[n(n+1)]", "1/[(n+1)(n+2)]", "1/[(n+4)(n+5)]"])
def test_telescoping_shifted_factors_normalize_together(text):
    assert suggest_math_pattern(text) == "series.telescoping.partial_fractions"
