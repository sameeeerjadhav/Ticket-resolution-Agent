"""Vector store facade: ChromaDB preferred, NumPy fallback otherwise."""

from __future__ import annotations

import logging
from typing import Any, Optional, Protocol

from app.core.config import settings
from app.rag.chunker import TextChunk
from app.rag.embeddings import EmbeddingProvider, collection_slug, get_embedding_service

logger = logging.getLogger(__name__)

COLLECTION_PREFIX = "support_knowledge"


class VectorStoreProtocol(Protocol):
    def add_chunks(self, chunks: list[TextChunk]) -> int: ...

    def delete_document(self, document_id: str) -> None: ...

    def similarity_search(
        self,
        query: str,
        top_k: int | None = None,
        similarity_threshold: float | None = None,
        document_id: Optional[str] = None,
    ) -> list[dict[str, Any]]: ...

    def count(self) -> int: ...

    def reset(self) -> None: ...


class ChromaVectorStore:
    def __init__(
        self,
        persist_directory: str | None = None,
        embedding_service: EmbeddingProvider | None = None,
    ):
        import chromadb
        from chromadb.config import Settings as ChromaSettings

        self.persist_directory = persist_directory or settings.chroma_persist_dir
        self.embedding_service = embedding_service or get_embedding_service()
        self.collection_name = (
            f"{COLLECTION_PREFIX}_{collection_slug(self.embedding_service.model_name)}"
        )
        self._client = chromadb.PersistentClient(
            path=self.persist_directory,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self._collection = self._client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    def add_chunks(self, chunks: list[TextChunk]) -> int:
        if not chunks:
            return 0
        embeddings = self.embedding_service.embed_texts([c.text for c in chunks])
        # Chroma metadata values must be primitive types.
        metadatas = []
        for chunk in chunks:
            clean_meta = {}
            for key, value in chunk.metadata.items():
                if value is None:
                    continue
                clean_meta[key] = value if isinstance(value, (str, int, float, bool)) else str(value)
            metadatas.append(clean_meta)

        self._collection.upsert(
            ids=[c.chunk_id for c in chunks],
            documents=[c.text for c in chunks],
            embeddings=embeddings,
            metadatas=metadatas,
        )
        logger.info("Upserted %s chunks into ChromaDB", len(chunks))
        return len(chunks)

    def delete_document(self, document_id: str) -> None:
        self._collection.delete(where={"document_id": str(document_id)})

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
        query_embedding = self.embedding_service.embed_query(query)
        where = {"document_id": str(document_id)} if document_id else None
        kwargs: dict[str, Any] = {
            "query_embeddings": [query_embedding],
            "n_results": max(top_k, 1),
            "include": ["documents", "metadatas", "distances"],
        }
        if where:
            kwargs["where"] = where

        results = self._collection.query(**kwargs)
        hits: list[dict[str, Any]] = []
        documents = (results.get("documents") or [[]])[0]
        metadatas = (results.get("metadatas") or [[]])[0]
        distances = (results.get("distances") or [[]])[0]
        ids = (results.get("ids") or [[]])[0]

        for chunk_id, document, metadata, distance in zip(
            ids, documents, metadatas, distances, strict=False
        ):
            similarity = 1.0 - float(distance)
            if similarity < threshold:
                continue
            meta = metadata or {}
            hits.append(
                {
                    "chunk_id": chunk_id,
                    "text": document,
                    "metadata": meta,
                    "score": round(similarity, 4),
                    "document_id": meta.get("document_id"),
                    "document_name": meta.get("document_name", "unknown"),
                    "page_number": meta.get("page_number"),
                }
            )
        return hits[:top_k]

    def count(self) -> int:
        return self._collection.count()

    def reset(self) -> None:
        try:
            self._client.delete_collection(self.collection_name)
        except Exception:  # noqa: BLE001
            logger.warning("Could not delete Chroma collection; recreating")
        self._collection = self._client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"},
        )


def create_vector_store(
    persist_directory: str | None = None,
    embedding_service: EmbeddingProvider | None = None,
) -> VectorStoreProtocol:
    try:
        store = ChromaVectorStore(
            persist_directory=persist_directory,
            embedding_service=embedding_service,
        )
        # Touch collection to validate runtime.
        store.count()
        logger.info("Using ChromaDB vector store")
        return store
    except Exception as exc:  # noqa: BLE001
        from app.rag.numpy_store import NumpyVectorStore

        logger.warning("ChromaDB unavailable (%s); using NumPy vector store", exc)
        return NumpyVectorStore(
            persist_directory=persist_directory,
            embedding_service=embedding_service,
        )


class VectorStoreService:
    """Backward-compatible wrapper used by services."""

    def __init__(
        self,
        persist_directory: str | None = None,
        embedding_service: EmbeddingProvider | None = None,
    ):
        self._store = create_vector_store(persist_directory, embedding_service)

    @property
    def similarity_threshold(self) -> float:
        return self._store.embedding_service.similarity_threshold

    def add_chunks(self, chunks: list[TextChunk]) -> int:
        return self._store.add_chunks(chunks)

    def delete_document(self, document_id: str) -> None:
        self._store.delete_document(document_id)

    def similarity_search(
        self,
        query: str,
        top_k: int | None = None,
        similarity_threshold: float | None = None,
        document_id: Optional[str] = None,
    ) -> list[dict[str, Any]]:
        return self._store.similarity_search(
            query=query,
            top_k=top_k,
            similarity_threshold=similarity_threshold,
            document_id=document_id,
        )

    def count(self) -> int:
        return self._store.count()

    def reset(self) -> None:
        self._store.reset()
