"""Split documents into overlapping character chunks."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from app.rag.document_processor import ExtractedDocument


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
    chunk_size: int = 800,
    chunk_overlap: int = 150,
) -> list[str]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be >= 0 and < chunk_size")

    cleaned = text.strip()
    if not cleaned:
        return []

    chunks: list[str] = []
    start = 0
    length = len(cleaned)
    while start < length:
        end = min(start + chunk_size, length)
        piece = cleaned[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= length:
            break
        start = end - chunk_overlap
    return chunks


def chunk_document(
    document: ExtractedDocument,
    document_id: str,
    chunk_size: int = 800,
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
