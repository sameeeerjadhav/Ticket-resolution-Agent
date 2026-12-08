"""Extract and clean text from uploaded knowledge documents."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader


SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md", ".markdown", ".docx"}


@dataclass
class ExtractedPage:
    page_number: int | None
    text: str


@dataclass
class ExtractedDocument:
    filename: str
    file_type: str
    pages: list[ExtractedPage]

    @property
    def full_text(self) -> str:
        return "\n\n".join(page.text for page in self.pages if page.text.strip())


def clean_text(text: str) -> str:
    text = text.replace("\x00", " ")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_txt(path: Path) -> ExtractedDocument:
    content = path.read_text(encoding="utf-8", errors="ignore")
    return ExtractedDocument(
        filename=path.name,
        file_type=path.suffix.lower().lstrip("."),
        pages=[ExtractedPage(page_number=1, text=clean_text(content))],
    )


def extract_markdown(path: Path) -> ExtractedDocument:
    return extract_txt(path)


def extract_pdf(path: Path) -> ExtractedDocument:
    reader = PdfReader(str(path))
    pages: list[ExtractedPage] = []
    for idx, page in enumerate(reader.pages, start=1):
        raw = page.extract_text() or ""
        pages.append(ExtractedPage(page_number=idx, text=clean_text(raw)))
    return ExtractedDocument(filename=path.name, file_type="pdf", pages=pages)


def extract_docx(path: Path) -> ExtractedDocument:
    from docx import Document

    document = Document(str(path))
    paragraphs = [p.text.strip() for p in document.paragraphs if p.text and p.text.strip()]
    text = clean_text("\n".join(paragraphs))
    return ExtractedDocument(
        filename=path.name,
        file_type="docx",
        pages=[ExtractedPage(page_number=1, text=text)],
    )


def extract_document(path: Path) -> ExtractedDocument:
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {suffix}")
    if suffix == ".pdf":
        return extract_pdf(path)
    if suffix == ".docx":
        return extract_docx(path)
    if suffix in {".md", ".markdown"}:
        return extract_markdown(path)
    return extract_txt(path)
