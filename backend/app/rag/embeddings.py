"""Embedding services: Gemini (primary) with a local Sentence-Transformers fallback.

The same model must embed both the knowledge-base chunks and the student's
question; vectors from different models are not comparable. Each model
therefore gets its own vector collection (see ``collection_slug``).
"""

from __future__ import annotations

import logging
import math
import re
from functools import lru_cache
from typing import Protocol, Sequence

from app.core.config import settings

logger = logging.getLogger(__name__)


class EmbeddingProvider(Protocol):
    provider: str
    model_name: str
    similarity_threshold: float

    def embed_texts(self, texts: Sequence[str]) -> list[list[float]]: ...

    def embed_query(self, text: str) -> list[float]: ...


def collection_slug(model_name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", model_name.lower()).strip("_")


def _normalize(vector: Sequence[float]) -> list[float]:
    norm = math.sqrt(sum(v * v for v in vector)) or 1.0
    return [float(v) / norm for v in vector]


class EmbeddingService:
    """Local Sentence-Transformers encoder (offline fallback)."""

    provider = "local"

    def __init__(self, model_name: str | None = None):
        self.model_name = model_name or settings.embedding_model
        self.similarity_threshold = settings.similarity_threshold
        self._model = None

    @property
    def model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            logger.info("Loading embedding model: %s", self.model_name)
            self._model = SentenceTransformer(self.model_name)
        return self._model

    def embed_texts(self, texts: Sequence[str]) -> list[list[float]]:
        if not texts:
            return []
        vectors = self.model.encode(
            list(texts),
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return [vector.tolist() for vector in vectors]

    def embed_query(self, text: str) -> list[float]:
        return self.embed_texts([text])[0]


class GeminiEmbeddingService:
    """Google ``gemini-embedding-001`` via the google-genai SDK.

    Chunks are embedded with task type RETRIEVAL_DOCUMENT and questions with
    RETRIEVAL_QUERY, so the model optimizes each side for search.
    """

    provider = "gemini"
    batch_size = 100

    def __init__(self, api_key: str | None = None, model_name: str | None = None):
        self.api_key = api_key if api_key is not None else settings.gemini_api_key
        self.model_name = model_name or settings.gemini_embedding_model
        self.similarity_threshold = settings.gemini_similarity_threshold
        self._client = None
        self._query_cache: dict[str, list[float]] = {}

    @property
    def client(self):
        if self._client is None:
            if not self.api_key:
                raise RuntimeError("GEMINI_API_KEY is required for Gemini embeddings")
            from google import genai

            self._client = genai.Client(api_key=self.api_key)
        return self._client

    def _embed(self, texts: Sequence[str], task_type: str) -> list[list[float]]:
        from google.genai import types

        vectors: list[list[float]] = []
        items = list(texts)
        for start in range(0, len(items), self.batch_size):
            batch = items[start : start + self.batch_size]
            response = self.client.models.embed_content(
                model=self.model_name,
                contents=batch,
                config=types.EmbedContentConfig(task_type=task_type),
            )
            vectors.extend(_normalize(item.values) for item in response.embeddings)
        return vectors

    def embed_texts(self, texts: Sequence[str]) -> list[list[float]]:
        if not texts:
            return []
        return self._embed(texts, "RETRIEVAL_DOCUMENT")

    def embed_query(self, text: str) -> list[float]:
        cached = self._query_cache.get(text)
        if cached is None:
            cached = self._embed([text], "RETRIEVAL_QUERY")[0]
            if len(self._query_cache) > 512:
                self._query_cache.clear()
            self._query_cache[text] = cached
        return cached


@lru_cache
def get_embedding_service() -> EmbeddingProvider:
    """Pick Gemini when a working key is configured, otherwise local MiniLM."""
    choice = settings.embedding_provider.lower()
    if choice in {"auto", "gemini"} and settings.gemini_api_key:
        service = GeminiEmbeddingService()
        try:
            service.embed_query("health check")
            logger.info("Using Gemini embeddings: %s", service.model_name)
            return service
        except Exception as exc:  # noqa: BLE001
            if choice == "gemini":
                raise
            logger.warning("Gemini embeddings unavailable (%s); using local model", exc)
    elif choice == "gemini":
        raise RuntimeError("EMBEDDING_PROVIDER=gemini requires GEMINI_API_KEY")
    local = EmbeddingService()
    logger.info("Using local embeddings: %s", local.model_name)
    return local
