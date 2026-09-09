#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from exam_intelligence.analysis.pipeline import analyze_project
from exam_intelligence.reporting import write_json_report, write_markdown_report
from exam_intelligence.storage.project import Project


def main() -> int:
    parser = argparse.ArgumentParser(description="Rebuild deterministic statistics and reports.")
    parser.add_argument("project", type=Path)
    args = parser.parse_args()
    project = Project(args.project)
    project.require()
    report = analyze_project(project)
    write_json_report(project, report)
    write_markdown_report(project, report)
    print(f"Rebuilt {len(report.pattern_frequencies)} pattern statistics.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
