from __future__ import annotations

from pathlib import Path


def image_review_record(path: Path) -> tuple[str, str, float, bool]:
    """Images are queued for agent inspection; OCR is intentionally not automatic."""
    return (
        f"[Image requires visual inspection: {path.name}]",
        "visual_review_required",
        0.0,
        True,
    )
