from __future__ import annotations

from pydantic import BaseModel, Field


class FrequencyRecord(BaseModel):
    key: str
    variant_count: int
    total_variants: int
    variant_rate: float
    sitting_count: int
    total_sittings: int
    sitting_rate: float
    question_count: int
    total_questions: int
    question_share: float


class ScoreBreakdown(BaseModel):
    key: str
    historical_frequency: float | None = None
    recent_frequency: float | None = None
    ease: float | None = None
    mark_value: float | None = None
    pattern_reuse: float | None = None
    student_mastery: float | None = None
    sos_score: float
    study_roi: float


class StudyItem(BaseModel):
    pattern: str
    topic: str
    category: str
    sos_score: float
    study_roi: float
    estimated_minutes: int
    historical_coverage: float
    rationale: list[str] = Field(default_factory=list)


class StudyPlan(BaseModel):
    target_grade: float
    max_grade: float
    safety_target: float
    available_hours: float | None = None
    estimated_coverage_low: float
    estimated_coverage_high: float
    items: list[StudyItem]
    warning: str


class AnalysisReport(BaseModel):
    generated_at: str
    dataset: dict[str, object]
    topic_frequencies: list[FrequencyRecord]
    pattern_frequencies: list[FrequencyRecord]
    recency: dict[str, dict[str, object]]
    scores: list[ScoreBreakdown]
    duplicates: list[dict[str, object]]
    plan: StudyPlan | None = None
