# Agent extraction contract

Import one JSON object with optional `exams`, `questions`, and `patterns` arrays.

```json
{
  "exams": [{
    "exam_id": "math1-2026-a",
    "course": "Mathematics I",
    "date": "2026",
    "sitting": "regular",
    "group": "A",
    "max_score": 10
  }],
  "questions": [{
    "question_id": "math1-2026-a-4a",
    "exam_id": "math1-2026-a",
    "question_number": "4",
    "subquestion": "A",
    "raw_text": "Determine convergence of sum n^5/2^n",
    "normalized_text": "determine convergence of sum n^k/a^n",
    "topic": "series",
    "pattern": "series.polynomial_over_exponential.ratio_test",
    "method": "ratio_test",
    "difficulty": "easy",
    "marks": null,
    "confidence": 0.94,
    "classification_source": "agent",
    "source": {"file": "exam.pdf", "page": 1}
  }]
}
```

Every subquestion is independent. `raw_text` is mandatory and must remain exact.
Confidence is 0–1; below 0.70 requires review. If text is unreadable, transcribe
only what is visible and record possible alternatives. Source file and page are
mandatory traceability fields (page may be null only for unpaged formats).
