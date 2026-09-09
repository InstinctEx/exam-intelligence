from __future__ import annotations

from pathlib import Path
from zipfile import ZipFile


class ExtractionUnavailable(RuntimeError):
    """Raised when a source needs an optional parser or agent inspection."""


def extract_text(path: Path) -> tuple[str, str, float, bool]:
    suffix = path.suffix.lower()
    if suffix in {".txt", ".md"}:
        return path.read_text(encoding="utf-8", errors="replace"), "native_text", 1.0, False
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise ExtractionUnavailable("Install 'exam-intelligence[documents]' for PDF extraction.") from exc
        pages = [page.extract_text() or "" for page in PdfReader(path).pages]
        text = "\n\n".join(f"[Page {index}]\n{value}" for index, value in enumerate(pages, 1))
        confidence = 0.9 if text.strip() else 0.0
        return text, "pdf_native_text", confidence, not bool(text.strip())
    if suffix == ".docx":
        try:
            from docx import Document
        except ImportError as exc:
            raise ExtractionUnavailable("Install 'exam-intelligence[documents]' for DOCX extraction.") from exc
        document = Document(path)
        text = "\n".join(paragraph.text for paragraph in document.paragraphs)
        with ZipFile(path) as archive:
            document_xml = archive.read("word/document.xml")
        has_legacy_equations = b"Equation.DSMT4" in document_xml or b"<w:object" in document_xml
        if has_legacy_equations:
            return text, "docx_text_legacy_equations_omitted", 0.60, True
        return text, "docx_parsed_text", 0.95, not bool(text.strip())
    raise ExtractionUnavailable(f"No native text extractor for {suffix}.")
