from __future__ import annotations

from difflib import SequenceMatcher

from exam_intelligence.extraction.normalization import math_structure_signature, normalize_text
from exam_intelligence.models import DuplicateMatch, Question


def find_duplicates(questions: list[Question], threshold: float = 0.72) -> list[DuplicateMatch]:
    matches: list[DuplicateMatch] = []
    for index, left in enumerate(questions):
        if left.pattern == "unknown":
            continue
        for right in questions[index + 1 :]:
            if left.pattern != right.pattern or left.exam_id == right.exam_id:
                continue
            structural = SequenceMatcher(
                None,
                math_structure_signature(left.raw_text),
                math_structure_signature(right.raw_text),
            ).ratio()
            lexical = SequenceMatcher(None, normalize_text(left.raw_text), normalize_text(right.raw_text)).ratio()
            similarity = round(0.8 * structural + 0.2 * lexical, 4)
            match_type = "near_exact" if similarity >= 0.88 else "structural"
            if similarity >= threshold or match_type == "structural":
                matches.append(
                    DuplicateMatch(
                        left_question_id=left.question_id,
                        right_question_id=right.question_id,
                        type=match_type,
                        similarity=similarity,
                        pattern=left.pattern,
                    )
                )
    return sorted(matches, key=lambda item: (-item.similarity, item.left_question_id))
