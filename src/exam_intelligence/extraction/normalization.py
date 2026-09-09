from __future__ import annotations

import re
import unicodedata


def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).lower()
    text = text.replace("−", "-").replace("×", "*").replace("÷", "/")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def math_structure_signature(text: str) -> str:
    """Replace incidental constants and variable names while retaining operators."""
    value = normalize_text(text)
    value = re.sub(r"\\(?:left|right|big|displaystyle)", "", value)
    value = re.sub(r"\b(?:exp)\s*\(\s*-?n\s*\)", "EXP_N", value)
    value = re.sub(r"\be\s*\^\s*\{?\s*-?n\s*\}?", "EXP_N", value)
    value = re.sub(r"\b[a-z]\b", "v", value)
    value = re.sub(r"\d+(?:\.\d+)?", "c", value)
    value = re.sub(r"\s+", "", value)
    return value


def suggest_math_pattern(text: str) -> str | None:
    """Conservative semantic aid; analytics never depend on this helper."""
    compact = normalize_text(text).replace(" ", "")
    polynomial = r"(?:n(?:\^\{?\d+\}?|\*\*\d+)?|n\*n)"
    exponential = r"(?:\d+\^\{?n\}?|e\^\{?n\}?|exp\(n\))"
    if re.search(polynomial + r"/" + exponential, compact):
        return "series.polynomial_over_exponential.ratio_test"
    if re.search(polynomial + r"\*?e\^\{?-n\}?", compact):
        return "series.polynomial_over_exponential.ratio_test"
    # Denominators made from consecutive affine factors, including shifted n.
    if re.search(r"1/\[?\(?n(?:\+\d+)?\)?\(?n\+\d+\)?\]?", compact):
        factors = [int(value) if value else 0 for value in re.findall(r"n(?:\+(\d+))?", compact)]
        if len(factors) >= 2 and abs(factors[0] - factors[1]) == 1:
            return "series.telescoping.partial_fractions"
    return None
