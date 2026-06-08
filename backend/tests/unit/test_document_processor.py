import pytest

from app.services.document_processor import ProcessingResult, process_text


def test_process_plain_text():
    content = b"Hello world. This is a test document. It has several sentences for testing purposes."
    result = process_text(content)

    assert isinstance(result, ProcessingResult)
    assert result.page_count == 1
    assert result.word_count > 0
    assert "Hello" in result.extracted_text
    assert result.language == "en"
    assert len(result.summary) > 0


def test_process_empty_text():
    result = process_text(b"")
    assert result.word_count == 0
    assert result.extracted_text == ""


def test_process_utf8_text():
    content = "Résumé with unicode characters: café, naïve.".encode("utf-8")
    result = process_text(content)
    assert "Résumé" in result.extracted_text


def test_detect_language_english():
    from app.services.document_processor import _detect_language

    text = "The quick brown fox jumps over the lazy dog. It is a well-known pangram."
    assert _detect_language(text) == "en"


def test_summarize_short_text():
    from app.services.document_processor import _summarize

    text = "First sentence. Second sentence here. Third sentence indeed."
    summary = _summarize(text, max_sentences=2)
    assert summary.count(".") >= 1
