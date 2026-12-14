"""Retrieval helpers with confidence estimation and query expansion."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from app.core.config import settings
from app.rag.vector_store import VectorStoreService

# Expand short/casual student phrasing so MiniLM matches campus KB wording.
QUERY_EXPANSIONS: list[tuple[re.Pattern[str], str]] = [
    (
        re.compile(r"\b(wi[\s-]?fi|wifi|wireless)\b", re.I),
        "campus Wi-Fi wireless network SU-Student hostel disconnect drops internet authentication",
    ),
    (
        re.compile(r"\b(password|sso|login|sign[\s-]?in|locked|mfa)\b", re.I),
        "campus SSO password reset account lock MFA forgot password sanjivani.edu",
    ),
    (
        re.compile(r"\b(lms|moodle|course|canvas)\b", re.I),
        "LMS learning management system course enrollment missing courses",
    ),
    (
        re.compile(r"\b(fee|fees|payment|dues|upi)\b", re.I),
        "fee portal payment dues fees.sanjivani.edu",
    ),
    (
        re.compile(r"\b(exam|hall[\s-]?ticket|hallticket)\b", re.I),
        "exam registration hall ticket exams portal",
    ),
    (
        re.compile(r"\b(email|outlook|imap|smtp)\b", re.I),
        "student email outlook IMAP SMTP sanjivani.edu",
    ),
    (
        re.compile(r"\b(library|opac)\b", re.I),
        "library catalog systems access",
    ),
    (
        re.compile(r"\b(lab|software|install|license|cad)\b", re.I),
        "lab software installation license server",
    ),
]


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
        top_k = top_k or settings.retrieval_top_k
        threshold = (
            settings.similarity_threshold
            if similarity_threshold is None
            else similarity_threshold
        )
        search_query = self._expand_query(query)

        hits = self.vector_store.similarity_search(
            query=search_query,
            top_k=top_k,
            similarity_threshold=threshold,
        )

        # Soft retry for short/casual questions that under-score against the KB.
        if not hits:
            hits = self.vector_store.similarity_search(
                query=search_query,
                top_k=top_k,
                similarity_threshold=max(0.18, threshold - 0.15),
            )

        if not hits and search_query != query:
            hits = self.vector_store.similarity_search(
                query=query,
                top_k=top_k,
                similarity_threshold=max(0.18, threshold - 0.15),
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

        # Prefer retrieval quality over a hard floor of 0.45 when threshold is lower.
        min_ok = min(max(threshold, 0.28), 0.42)
        insufficient = len(hits) == 0 or confidence < min_ok

        return RetrievalResult(
            query=query,
            documents=hits,
            confidence=confidence,
            context_text=context_text,
            insufficient_context=insufficient,
        )

    @staticmethod
    def _expand_query(query: str) -> str:
        extras: list[str] = []
        for pattern, expansion in QUERY_EXPANSIONS:
            if pattern.search(query):
                extras.append(expansion)
        if not extras:
            return query
        # Keep the student wording first, then add campus KB terms.
        return f"{query.strip()} {' '.join(extras)}"

    @staticmethod
    def _estimate_confidence(hits: list[dict[str, Any]]) -> float:
        if not hits:
            return 0.0
        scores = [float(h.get("score") or 0.0) for h in hits]
        top = scores[0]
        mean_top3 = sum(scores[:3]) / min(3, len(scores))
        # Blend top hit strength with shortlist consistency.
        return round((0.7 * top) + (0.3 * mean_top3), 4)
