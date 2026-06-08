"""
Local document processor (mirrors the Lambda worker logic).

Used when USE_LOCAL_WORKER=true so the app is fully functional
without deploying to AWS.
"""

import io
import re
from dataclasses import dataclass

from app.core.config import get_settings

settings = get_settings()


@dataclass
class ProcessingResult:
    extracted_text: str
    page_count: int
    word_count: int
    language: str
    summary: str


def _detect_language(text: str) -> str:
    sample = text[:500].lower()
    common_english = {"the", "is", "and", "of", "to", "a", "in", "that", "it", "for"}
    words = set(sample.split())
    overlap = words & common_english
    return "en" if len(overlap) >= 3 else "unknown"


def _summarize(text: str, max_sentences: int = 3) -> str:
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    meaningful = [s for s in sentences if len(s.split()) > 5]
    return " ".join(meaningful[:max_sentences]) or text[:300]


def process_pdf(file_bytes: bytes) -> ProcessingResult:
    try:
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(file_bytes))
        pages = []
        for page in reader.pages:
            text = page.extract_text() or ""
            pages.append(text)

        full_text = "\n\n".join(pages)
        word_count = len(full_text.split())

        return ProcessingResult(
            extracted_text=full_text,
            page_count=len(reader.pages),
            word_count=word_count,
            language=_detect_language(full_text),
            summary=_summarize(full_text),
        )
    except Exception as exc:
        raise RuntimeError(f"PDF processing failed: {exc}") from exc


def process_docx(file_bytes: bytes) -> ProcessingResult:
    try:
        from docx import Document

        doc = Document(io.BytesIO(file_bytes))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        full_text = "\n\n".join(paragraphs)
        word_count = len(full_text.split())

        return ProcessingResult(
            extracted_text=full_text,
            page_count=1,
            word_count=word_count,
            language=_detect_language(full_text),
            summary=_summarize(full_text),
        )
    except Exception as exc:
        raise RuntimeError(f"DOCX processing failed: {exc}") from exc


def process_text(file_bytes: bytes) -> ProcessingResult:
    try:
        text = file_bytes.decode("utf-8", errors="replace")
        word_count = len(text.split())

        return ProcessingResult(
            extracted_text=text,
            page_count=1,
            word_count=word_count,
            language=_detect_language(text),
            summary=_summarize(text),
        )
    except Exception as exc:
        raise RuntimeError(f"Text processing failed: {exc}") from exc


def process_image(file_bytes: bytes) -> ProcessingResult:
    try:
        from PIL import Image

        img = Image.open(io.BytesIO(file_bytes))
        description = f"Image file: {img.format}, size {img.width}x{img.height}px, mode {img.mode}"
        return ProcessingResult(
            extracted_text=description,
            page_count=1,
            word_count=len(description.split()),
            language="en",
            summary=description,
        )
    except Exception as exc:
        raise RuntimeError(f"Image processing failed: {exc}") from exc


def process_document(file_bytes: bytes, content_type: str, filename: str) -> ProcessingResult:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    if content_type == "application/pdf" or ext == "pdf":
        return process_pdf(file_bytes)
    elif content_type in (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ) or ext == "docx":
        return process_docx(file_bytes)
    elif content_type.startswith("text/") or ext == "txt":
        return process_text(file_bytes)
    elif content_type.startswith("image/") or ext in ("png", "jpg", "jpeg"):
        return process_image(file_bytes)
    else:
        raise ValueError(f"Unsupported file type: {content_type} ({ext})")
