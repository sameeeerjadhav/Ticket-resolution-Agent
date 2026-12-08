"""Retrieval helpers with confidence estimation."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from app.core.config import settings
from app.rag.vector_store import VectorStoreService


@dataclass
class RetrievalResult:
    query: str
    documents: list[dict[str, Any]] = field(default_factory=list)
    confidence: float = 0.0
    context_text: str = ""
    insufficient_context: bool = True

    def to_citation_dicts(self) -> list[dict[str, Any]]:
        citations = []
        for doc in self.documents:
            citations.append(
                {
                    "document_id": str(doc.get("document_id")) if doc.get("document_id") else None,
                    "document_name": doc.get("document_name", "unknown"),
                    "chunk_id": doc.get("chunk_id"),
                    "page_number": doc.get("page_number"),
                    "excerpt": (doc.get("text") or "")[:280],
                    "score": float(doc.get("score") or 0.0),
                }
            )
        return citations


class Retriever:
    def __init__(self, vector_store: Any = None):
        # Accept VectorStoreService or compatible stores (e.g. NumpyVectorStore).
        self.vector_store = vector_store or VectorStoreService()

    def retrieve(
        self,
        query: str,
        top_k: int | None = None,
        similarity_threshold: float | None = None,
    ) -> RetrievalResult:
        hits = self.vector_store.similarity_search(
            query=query,
            top_k=top_k or settings.retrieval_top_k,
            similarity_threshold=similarity_threshold,
        )
        confidence = self._estimate_confidence(hits)
        context_parts = []
        for idx, hit in enumerate(hits, start=1):
            page = hit.get("page_number")
            page_label = f", page {page}" if page else ""
            context_parts.append(
                f"[{idx}] Source: {hit.get('document_name')}{page_label}\n{hit.get('text')}"
            )
        context_text = "\n\n".join(context_parts)
        insufficient = confidence < max(
            settings.similarity_threshold, 0.45
        ) or len(hits) == 0

        return RetrievalResult(
            query=query,
            documents=hits,
            confidence=confidence,
            context_text=context_text,
            insufficient_context=insufficient,
        )

    @staticmethod
    def _estimate_confidence(hits: list[dict[str, Any]]) -> float:
        if not hits:
            return 0.0
        scores = [float(h.get("score") or 0.0) for h in hits]
        top = scores[0]
        mean_top3 = sum(scores[:3]) / min(3, len(scores))
        # Blend top hit strength with shortlist consistency.
        return round((0.7 * top) + (0.3 * mean_top3), 4)
