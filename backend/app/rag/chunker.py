"""Split documents into overlapping character chunks."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Optional

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.rag.document_processor import ExtractedDocument


@lru_cache
def _splitter(chunk_size: int, chunk_overlap: int) -> RecursiveCharacterTextSplitter:
    # Word-level pieces (shorter than the overlap) let the splitter carry
    # ~chunk_overlap characters into the next chunk without cutting words.
    # Newlines are not separators, so headings and list structure stay intact.
    return RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=[" ", ""],
    )


@dataclass
class TextChunk:
    chunk_id: str
    document_name: str
    page_number: Optional[int]
    text: str
    chunk_index: int
    metadata: dict


def chunk_text(
    text: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 150,
) -> list[str]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be >= 0 and < chunk_size")

    cleaned = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    if not cleaned:
        return []

    pieces = _splitter(chunk_size, chunk_overlap).split_text(cleaned)
    return [piece.strip() for piece in pieces if piece.strip()]


def chunk_document(
    document: ExtractedDocument,
    document_id: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 150,
) -> list[TextChunk]:
    results: list[TextChunk] = []
    global_index = 0

    for page in document.pages:
        page_chunks = chunk_text(page.text, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        for local_idx, text in enumerate(page_chunks):
            chunk_id = f"{document_id}-{global_index}"
            results.append(
                TextChunk(
                    chunk_id=chunk_id,
                    document_name=document.filename,
                    page_number=page.page_number,
                    text=text,
                    chunk_index=global_index,
                    metadata={
                        "document_id": document_id,
                        "document_name": document.filename,
                        "chunk_id": chunk_id,
                        "page_number": page.page_number,
                        "chunk_index": global_index,
                        "file_type": document.file_type,
                        "local_page_chunk": local_idx,
                    },
                )
            )
            global_index += 1
    return results
