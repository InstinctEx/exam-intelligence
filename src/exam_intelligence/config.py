from __future__ import annotations

from pathlib import Path

STATE_DIR_NAME = ".exam-intelligence"
SUPPORTED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".webp", ".txt", ".md", ".docx", ".json"}


def state_dir(root: Path | None = None) -> Path:
    return (root or Path.cwd()) / STATE_DIR_NAME
