"""End-to-end RAG ingest + retrieve helpers."""

from __future__ import annotations

from pathlib import Path

from sqlalchemy.orm import Session

from app.rag.retriever import RetrievalResult, Retriever
from app.services.knowledge_service import KnowledgeService


class RAGPipeline:
    def __init__(self, db: Session):
        self.db = db
        self.knowledge = KnowledgeService(db)
        self.retriever = Retriever(self.knowledge.vector_store)

    def ensure_seeded(self) -> dict:
        return self.knowledge.seed_knowledge_base()

    def retrieve(self, query: str, **kwargs) -> RetrievalResult:
        return self.retriever.retrieve(query, **kwargs)

    def ingest_path(self, path: Path) -> object:
        return self.knowledge.index_file(path)
