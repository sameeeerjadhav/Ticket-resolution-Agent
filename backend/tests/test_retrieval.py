"""Integration test for embeddings + vector retrieval."""

from pathlib import Path

import pytest

from app.rag.chunker import chunk_document
from app.rag.document_processor import extract_document
from app.rag.embeddings import EmbeddingService
from app.rag.numpy_store import NumpyVectorStore
from app.rag.retriever import Retriever


@pytest.fixture(scope="module")
def embedding_service() -> EmbeddingService:
    return EmbeddingService(model_name="all-MiniLM-L6-v2")


def test_retrieve_password_reset(tmp_path: Path, embedding_service: EmbeddingService) -> None:
    doc_path = Path("data/knowledge_base/01_campus_sso_password.md")
    if not doc_path.exists():
        pytest.skip("knowledge base seed file missing")

    extracted = extract_document(doc_path)
    chunks = chunk_document(extracted, document_id="1", chunk_size=500, chunk_overlap=80)
    store = NumpyVectorStore(
        persist_directory=str(tmp_path / "vectors"),
        embedding_service=embedding_service,
    )
    store.add_chunks(chunks)
    retriever = Retriever(vector_store=store)  # type: ignore[arg-type]
    result = retriever.retrieve(
        "How do I reset my campus SSO password if I did not get the email?",
        top_k=3,
        similarity_threshold=0.2,
    )
    assert result.documents
    assert result.confidence > 0.2
    joined = " ".join(d["text"].lower() for d in result.documents)
    assert "password" in joined or "sso" in joined
