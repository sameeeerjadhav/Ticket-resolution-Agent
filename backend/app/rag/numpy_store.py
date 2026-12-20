"""Lightweight persistent vector store used when ChromaDB is unavailable."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Optional

import numpy as np

from app.core.config import settings
from app.rag.chunker import TextChunk
from app.rag.embeddings import EmbeddingProvider, collection_slug, get_embedding_service

logger = logging.getLogger(__name__)


class NumpyVectorStore:
    """Cosine-similarity store persisted as JSON + .npy files."""

    def __init__(
        self,
        persist_directory: str | None = None,
        embedding_service: EmbeddingProvider | None = None,
    ):
        self.persist_directory = Path(persist_directory or settings.chroma_persist_dir)
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        self.embedding_service = embedding_service or get_embedding_service()
        slug = collection_slug(self.embedding_service.model_name)
        self.meta_path = self.persist_directory / f"numpy_store_{slug}_meta.json"
        self.emb_path = self.persist_directory / f"numpy_store_{slug}_embeddings.npy"
        self._ids: list[str] = []
        self._documents: list[str] = []
        self._metadatas: list[dict[str, Any]] = []
        self._embeddings: Optional[np.ndarray] = None
        self._load()

    @property
    def similarity_threshold(self) -> float:
        return self.embedding_service.similarity_threshold

    def _load(self) -> None:
        if not self.meta_path.exists() or not self.emb_path.exists():
            self._embeddings = np.zeros((0, 1), dtype=np.float32)
            return
        payload = json.loads(self.meta_path.read_text(encoding="utf-8"))
        self._ids = payload.get("ids", [])
        self._documents = payload.get("documents", [])
        self._metadatas = payload.get("metadatas", [])
        self._embeddings = np.load(self.emb_path)

    def _save(self) -> None:
        payload = {
            "ids": self._ids,
            "documents": self._documents,
            "metadatas": self._metadatas,
        }
        self.meta_path.write_text(json.dumps(payload), encoding="utf-8")
        if self._embeddings is None:
            self._embeddings = np.zeros((0, 1), dtype=np.float32)
        np.save(self.emb_path, self._embeddings)

    def add_chunks(self, chunks: list[TextChunk]) -> int:
        if not chunks:
            return 0
        vectors = np.array(
            self.embedding_service.embed_texts([c.text for c in chunks]),
            dtype=np.float32,
        )
        for idx, chunk in enumerate(chunks):
            if chunk.chunk_id in self._ids:
                existing = self._ids.index(chunk.chunk_id)
                self._documents[existing] = chunk.text
                self._metadatas[existing] = chunk.metadata
                self._embeddings[existing] = vectors[idx]
            else:
                self._ids.append(chunk.chunk_id)
                self._documents.append(chunk.text)
                self._metadatas.append(chunk.metadata)
                if self._embeddings is None or self._embeddings.size == 0:
                    self._embeddings = vectors[idx : idx + 1]
                else:
                    self._embeddings = np.vstack([self._embeddings, vectors[idx : idx + 1]])
        self._save()
        return len(chunks)

    def delete_document(self, document_id: str) -> None:
        keep = [
            i
            for i, meta in enumerate(self._metadatas)
            if str(meta.get("document_id")) != str(document_id)
        ]
        self._ids = [self._ids[i] for i in keep]
        self._documents = [self._documents[i] for i in keep]
        self._metadatas = [self._metadatas[i] for i in keep]
        if self._embeddings is not None and len(keep) > 0:
            self._embeddings = self._embeddings[keep]
        else:
            self._embeddings = np.zeros((0, 1), dtype=np.float32)
        self._save()

    def similarity_search(
        self,
        query: str,
        top_k: int | None = None,
        similarity_threshold: float | None = None,
        document_id: Optional[str] = None,
    ) -> list[dict[str, Any]]:
        top_k = top_k or settings.retrieval_top_k
        threshold = (
            self.embedding_service.similarity_threshold
            if similarity_threshold is None
            else similarity_threshold
        )
        if self._embeddings is None or len(self._ids) == 0:
            return []

        query_vec = np.array(self.embedding_service.embed_query(query), dtype=np.float32)
        matrix = self._embeddings
        # Cosine similarity for normalized vectors ~= dot product
        norms = np.linalg.norm(matrix, axis=1) * (np.linalg.norm(query_vec) + 1e-12)
        scores = (matrix @ query_vec) / (norms + 1e-12)

        candidates = []
        for idx, score in enumerate(scores.tolist()):
            meta = self._metadatas[idx]
            if document_id and str(meta.get("document_id")) != str(document_id):
                continue
            if score < threshold:
                continue
            candidates.append((idx, float(score)))

        candidates.sort(key=lambda item: item[1], reverse=True)
        hits = []
        for idx, score in candidates[:top_k]:
            meta = self._metadatas[idx]
            hits.append(
                {
                    "chunk_id": self._ids[idx],
                    "text": self._documents[idx],
                    "metadata": meta,
                    "score": round(score, 4),
                    "document_id": meta.get("document_id"),
                    "document_name": meta.get("document_name", "unknown"),
                    "page_number": meta.get("page_number"),
                }
            )
        return hits

    def count(self) -> int:
        return len(self._ids)

    def reset(self) -> None:
        self._ids = []
        self._documents = []
        self._metadatas = []
        self._embeddings = np.zeros((0, 1), dtype=np.float32)
        self._save()
        logger.info("Numpy vector store reset")
