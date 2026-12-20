"""Unit tests for embedding provider selection and the Gemini adapter."""

from types import SimpleNamespace

from app.rag import embeddings
from app.rag.embeddings import GeminiEmbeddingService, collection_slug


class _FakeModels:
    def __init__(self) -> None:
        self.calls: list[tuple[list[str], str]] = []

    def embed_content(self, model, contents, config):
        self.calls.append((list(contents), config.task_type))
        return SimpleNamespace(
            embeddings=[SimpleNamespace(values=[3.0, 4.0]) for _ in contents]
        )


def _service() -> tuple[GeminiEmbeddingService, _FakeModels]:
    service = GeminiEmbeddingService(api_key="test-key", model_name="gemini-embedding-001")
    models = _FakeModels()
    service._client = SimpleNamespace(models=models)
    return service, models


def test_gemini_uses_retrieval_task_types_and_normalizes() -> None:
    service, models = _service()
    docs = service.embed_texts(["chunk one", "chunk two"])
    query = service.embed_query("reset password")

    assert docs == [[0.6, 0.8], [0.6, 0.8]]
    assert query == [0.6, 0.8]
    assert models.calls[0][1] == "RETRIEVAL_DOCUMENT"
    assert models.calls[1][1] == "RETRIEVAL_QUERY"


def test_gemini_query_embeddings_are_cached() -> None:
    service, models = _service()
    service.embed_query("wifi drops")
    service.embed_query("wifi drops")
    assert len(models.calls) == 1


def test_auto_provider_falls_back_to_local_without_key(monkeypatch) -> None:
    monkeypatch.setattr(embeddings.settings, "gemini_api_key", "")
    monkeypatch.setattr(embeddings.settings, "embedding_provider", "auto")
    embeddings.get_embedding_service.cache_clear()
    try:
        service = embeddings.get_embedding_service()
        assert service.provider == "local"
    finally:
        embeddings.get_embedding_service.cache_clear()


def test_collection_slug_is_chroma_safe() -> None:
    assert collection_slug("gemini-embedding-001") == "gemini_embedding_001"
    assert collection_slug("all-MiniLM-L6-v2") == "all_minilm_l6_v2"
