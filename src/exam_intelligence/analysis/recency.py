from __future__ import annotations

import re
from collections import defaultdict
from typing import Any

from exam_intelligence.models import Exam, Question


def exam_sort_key(exam: Exam) -> tuple[str, str, str]:
    return (exam.date or "", exam.sitting or "", exam.group or "")


def calculate_recency(exams: list[Exam], questions: list[Question]) -> dict[str, dict[str, Any]]:
    ordered = sorted(exams, key=exam_sort_key)
    exam_patterns: dict[str, set[str]] = defaultdict(set)
    for question in questions:
        exam_patterns[question.exam_id].add(question.pattern)
    patterns = sorted({question.pattern for question in questions})
    sitting_order: list[str] = []
    for exam in ordered:
        if exam.sitting_key not in sitting_order:
            sitting_order.append(exam.sitting_key)
    sitting_patterns: dict[str, set[str]] = defaultdict(set)
    for exam in ordered:
        sitting_patterns[exam.sitting_key].update(exam_patterns[exam.exam_id])

    result: dict[str, dict[str, Any]] = {}
    for pattern in patterns:
        appearances = [index for index, exam in enumerate(ordered) if pattern in exam_patterns[exam.exam_id]]
        consecutive = 0
        for exam in reversed(ordered):
            if pattern not in exam_patterns[exam.exam_id]:
                break
            consecutive += 1
        last_index = appearances[-1] if appearances else None
        appearing_sittings = [
            index
            for index, sitting in enumerate(sitting_order)
            if pattern in sitting_patterns[sitting]
        ]
        last_sitting_index = appearing_sittings[-1] if appearing_sittings else None
        result[pattern] = {
            "last_3_variants_rate": _window_rate(ordered, exam_patterns, pattern, 3),
            "last_5_variants_rate": _window_rate(ordered, exam_patterns, pattern, 5),
            "last_3_sittings_rate": _window_rate(sitting_order, sitting_patterns, pattern, 3),
            "last_5_sittings_rate": _window_rate(sitting_order, sitting_patterns, pattern, 5),
            "consecutive_appearances": consecutive,
            "last_appearance": ordered[last_index].exam_id if last_index is not None else None,
            "variants_since_last_appearance": len(ordered) - 1 - last_index if last_index is not None else None,
            "sittings_since_last_appearance": (
                len(sitting_order) - 1 - last_sitting_index
                if last_sitting_index is not None
                else None
            ),
            "years_since_last_appearance": _years_since(
                ordered[last_index].date if last_index is not None else None,
                ordered[-1].date if ordered else None,
            ),
        }
    return result


def _window_rate(order: list[Any], mapping: dict[str, set[str]], pattern: str, size: int) -> float:
    window = order[-size:]
    if not window:
        return 0.0
    keys = [item.exam_id if isinstance(item, Exam) else item for item in window]
    return round(100 * sum(pattern in mapping[key] for key in keys) / len(keys), 4)


def _years_since(older: str | None, newer: str | None) -> int | None:
    if not older or not newer:
        return None
    older_match = re.search(r"\d{4}", older)
    newer_match = re.search(r"\d{4}", newer)
    if not older_match or not newer_match:
        return None
    return max(0, int(newer_match.group()) - int(older_match.group()))
