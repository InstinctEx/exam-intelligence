#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from exam_intelligence.cli import command_doctor
from exam_intelligence.storage.project import Project


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate an exam-intelligence project.")
    parser.add_argument("project", type=Path)
    args = parser.parse_args()
    project = Project(args.project)
    project.require()
    return command_doctor(project, args)


if __name__ == "__main__":
    raise SystemExit(main())
