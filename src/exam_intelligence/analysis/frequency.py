from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable

from exam_intelligence.models import Exam, FrequencyRecord, Question


def calculate_frequencies(
    exams: list[Exam],
    questions: list[Question],
    key: Callable[[Question], str],
) -> list[FrequencyRecord]:
    exam_by_id = {exam.exam_id: exam for exam in exams}
    valid_questions = [question for question in questions if question.exam_id in exam_by_id]
    variants_by_key: dict[str, set[str]] = defaultdict(set)
    sittings_by_key: dict[str, set[str]] = defaultdict(set)
    questions_by_key: dict[str, int] = defaultdict(int)
    all_sittings = {exam.sitting_key for exam in exams}

    for question in valid_questions:
        value = key(question) or "unknown"
        exam = exam_by_id[question.exam_id]
        variants_by_key[value].add(exam.exam_id)
        sittings_by_key[value].add(exam.sitting_key)
        questions_by_key[value] += 1

    records = []
    for value in questions_by_key:
        variant_count = len(variants_by_key[value])
        sitting_count = len(sittings_by_key[value])
        question_count = questions_by_key[value]
        records.append(
            FrequencyRecord(
                key=value,
                variant_count=variant_count,
                total_variants=len(exams),
                variant_rate=_percent(variant_count, len(exams)),
                sitting_count=sitting_count,
                total_sittings=len(all_sittings),
                sitting_rate=_percent(sitting_count, len(all_sittings)),
                question_count=question_count,
                total_questions=len(valid_questions),
                question_share=_percent(question_count, len(valid_questions)),
            )
        )
    return sorted(records, key=lambda item: (-item.variant_rate, -item.question_count, item.key))


def topic_frequencies(exams: list[Exam], questions: list[Question]) -> list[FrequencyRecord]:
    return calculate_frequencies(exams, questions, lambda question: question.topic)


def pattern_frequencies(exams: list[Exam], questions: list[Question]) -> list[FrequencyRecord]:
    return calculate_frequencies(exams, questions, lambda question: question.pattern)


def _percent(numerator: int | float, denominator: int | float) -> float:
    return round(100 * numerator / denominator, 4) if denominator else 0.0
