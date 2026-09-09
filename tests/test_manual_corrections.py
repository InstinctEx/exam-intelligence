from exam_intelligence.models import Question, SourceLocation
from exam_intelligence.storage.project import Project


def test_manual_pattern_survives_reanalysis_import(tmp_path):
    project = Project(tmp_path)
    project.initialize()
    manual = Question(question_id="q1", exam_id="e1", question_number="1", raw_text="x", topic="series", pattern="series.geometric", confidence=1, classification_source="manual", source=SourceLocation(file="x"))
    project.upsert_questions([manual])
    agent = Question(question_id="q1", exam_id="e1", question_number="1", raw_text="x", topic="integral", pattern="integral.basic_power", confidence=.9, classification_source="agent", source=SourceLocation(file="x"))
    project.upsert_questions([agent])
    saved = project.questions()[0]
    assert saved.pattern == "series.geometric"
    assert saved.classification_source == "manual"
