"""
Standalone document processor for the Lambda worker.

Kept separate from the backend package so the Lambda zip has
no FastAPI/SQLAlchemy dependency.
"""

import io
import re
from dataclasses import dataclass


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
    return "en" if len(set(sample.split()) & common_english) >= 3 else "unknown"


def _summarize(text: str, max_sentences: int = 3) -> str:
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    meaningful = [s for s in sentences if len(s.split()) > 5]
    return " ".join(meaningful[:max_sentences]) or text[:300]


def process_pdf(file_bytes: bytes) -> ProcessingResult:
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(file_bytes))
    full_text = "\n\n".join(page.extract_text() or "" for page in reader.pages)
    return ProcessingResult(
        extracted_text=full_text,
        page_count=len(reader.pages),
        word_count=len(full_text.split()),
        language=_detect_language(full_text),
        summary=_summarize(full_text),
    )


def process_docx(file_bytes: bytes) -> ProcessingResult:
    from docx import Document

    doc = Document(io.BytesIO(file_bytes))
    full_text = "\n\n".join(p.text for p in doc.paragraphs if p.text.strip())
    return ProcessingResult(
        extracted_text=full_text,
        page_count=1,
        word_count=len(full_text.split()),
        language=_detect_language(full_text),
        summary=_summarize(full_text),
    )


def process_text(file_bytes: bytes) -> ProcessingResult:
    text = file_bytes.decode("utf-8", errors="replace")
    return ProcessingResult(
        extracted_text=text,
        page_count=1,
        word_count=len(text.split()),
        language=_detect_language(text),
        summary=_summarize(text),
    )


def process_image(file_bytes: bytes) -> ProcessingResult:
    from PIL import Image

    img = Image.open(io.BytesIO(file_bytes))
    description = f"Image: {img.format}, {img.width}x{img.height}px, mode={img.mode}"
    return ProcessingResult(
        extracted_text=description,
        page_count=1,
        word_count=len(description.split()),
        language="en",
        summary=description,
    )


def process_document(file_bytes: bytes, content_type: str, filename: str) -> ProcessingResult:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if content_type == "application/pdf" or ext == "pdf":
        return process_pdf(file_bytes)
    elif "wordprocessingml" in content_type or ext == "docx":
        return process_docx(file_bytes)
    elif content_type.startswith("text/") or ext == "txt":
        return process_text(file_bytes)
    elif content_type.startswith("image/") or ext in ("png", "jpg", "jpeg"):
        return process_image(file_bytes)
    raise ValueError(f"Unsupported file type: {content_type} ({ext})")
