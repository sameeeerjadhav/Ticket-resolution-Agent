"""Unit tests for document cleaning and chunking."""

from pathlib import Path

from app.rag.chunker import chunk_document, chunk_text
from app.rag.document_processor import ExtractedDocument, ExtractedPage, clean_text, extract_document


def test_clean_text_collapses_whitespace() -> None:
    raw = "Hello   world\r\n\r\n\r\nNext"
    assert clean_text(raw) == "Hello world\n\nNext"


def test_chunk_overlap() -> None:
    text = "a" * 1000
    chunks = chunk_text(text, chunk_size=400, chunk_overlap=100)
    assert len(chunks) >= 3
    # Overlap means consecutive chunks share content.
    assert chunks[0][-50:] == chunks[1][:50]


def test_chunk_document_metadata(tmp_path: Path) -> None:
    path = tmp_path / "sample.txt"
    path.write_text("Troubleshooting login issues. " * 40, encoding="utf-8")
    extracted = extract_document(path)
    chunks = chunk_document(extracted, document_id="42", chunk_size=200, chunk_overlap=40)
    assert chunks
    assert chunks[0].metadata["document_id"] == "42"
    assert chunks[0].document_name == "sample.txt"


def test_extract_markdown_roundtrip(tmp_path: Path) -> None:
    path = tmp_path / "guide.md"
    path.write_text("# Title\n\nReset password steps.", encoding="utf-8")
    doc = extract_document(path)
    assert isinstance(doc, ExtractedDocument)
    assert "Reset password" in doc.full_text
    assert doc.pages[0].page_number == 1
