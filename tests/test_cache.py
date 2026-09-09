from exam_intelligence.extraction.loader import add_sources
from exam_intelligence.storage.project import Project


def test_unchanged_file_is_cached_and_changed_file_reprocessed(tmp_path, temp_source):
    project = Project(tmp_path / "project")
    project.initialize()
    first = add_sources(project, temp_source, "exam")
    second = add_sources(project, temp_source, "exam")
    temp_source.write_text("changed", encoding="utf-8")
    third = add_sources(project, temp_source, "exam")
    assert first.new == 1
    assert second.cached == 1
    assert third.changed == 1
