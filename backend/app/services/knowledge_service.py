"""Knowledge base ingestion and management."""

from __future__ import annotations

import logging
import shutil
import uuid
from pathlib import Path

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.knowledge import KnowledgeDocument
from app.rag.chunker import chunk_document
from app.rag.document_processor import SUPPORTED_EXTENSIONS, extract_document
from app.rag.vector_store import VectorStoreService

logger = logging.getLogger(__name__)


class KnowledgeService:
    def __init__(self, db: Session, vector_store: VectorStoreService | None = None):
        self.db = db
        self.vector_store = vector_store or VectorStoreService()

    def list_documents(self) -> list[KnowledgeDocument]:
        return (
            self.db.query(KnowledgeDocument)
            .order_by(KnowledgeDocument.uploaded_at.desc())
            .all()
        )

    async def upload_document(self, file: UploadFile) -> KnowledgeDocument:
        if not file.filename:
            raise ValueError("Filename is required")

        suffix = Path(file.filename).suffix.lower()
        if suffix not in SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported file type '{suffix}'. Allowed: {sorted(SUPPORTED_EXTENSIONS)}"
            )

        content = await file.read()
        if len(content) > settings.max_upload_bytes:
            raise ValueError(
                f"File exceeds maximum size of {settings.max_upload_size_mb} MB"
            )

        upload_dir = Path(settings.upload_dir)
        upload_dir.mkdir(parents=True, exist_ok=True)
        safe_name = f"{uuid.uuid4().hex}_{Path(file.filename).name}"
        dest = upload_dir / safe_name
        dest.write_bytes(content)

        return self.index_file(dest, original_filename=Path(file.filename).name)

    def index_file(
        self,
        path: Path,
        original_filename: str | None = None,
        document_id: str | None = None,
    ) -> KnowledgeDocument:
        extracted = extract_document(path)
        filename = original_filename or path.name

        record = KnowledgeDocument(
            filename=filename,
            file_type=extracted.file_type,
            chunk_count=0,
            status="indexing",
        )
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)

        doc_id = document_id or str(record.id)
        chunks = chunk_document(
            extracted,
            document_id=doc_id,
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
        )
        # Ensure metadata uses DB id for delete/reindex consistency.
        for chunk in chunks:
            chunk.metadata["document_id"] = str(record.id)
            chunk.chunk_id = f"{record.id}-{chunk.chunk_index}"

        count = self.vector_store.add_chunks(chunks)
        record.chunk_count = count
        record.status = "indexed"
        self.db.commit()
        self.db.refresh(record)
        logger.info("Indexed %s (%s chunks)", filename, count)
        return record

    def delete_document(self, document_id: int) -> None:
        record = (
            self.db.query(KnowledgeDocument)
            .filter(KnowledgeDocument.id == document_id)
            .first()
        )
        if not record:
            raise ValueError("Document not found")
        self.vector_store.delete_document(str(document_id))
        self.db.delete(record)
        self.db.commit()

    def reindex_all(self) -> dict:
        """Re-index all markdown/txt files from the seed knowledge base directory."""
        kb_dir = Path(settings.knowledge_base_dir)
        if not kb_dir.exists():
            raise ValueError("Knowledge base directory does not exist")

        # Clear vector store and DB records, then re-add seed files.
        self.vector_store.reset()
        existing = self.db.query(KnowledgeDocument).all()
        for record in existing:
            self.db.delete(record)
        self.db.commit()

        indexed = []
        for path in sorted(kb_dir.iterdir()):
            if path.suffix.lower() in SUPPORTED_EXTENSIONS and path.is_file():
                indexed.append(self.index_file(path))
        return {
            "indexed_count": len(indexed),
            "documents": [doc.filename for doc in indexed],
        }

    def seed_knowledge_base(self) -> dict:
        """Index bundled synthetic knowledge documents if none exist."""
        existing = self.db.query(KnowledgeDocument).count()
        if existing > 0 and self.vector_store.count() > 0:
            return {"skipped": True, "existing": existing}

        kb_dir = Path(settings.knowledge_base_dir)
        if not kb_dir.exists():
            return {"skipped": True, "reason": "knowledge_base_dir missing"}

        if existing > 0:
            # DB has records but vector store empty; force reindex.
            return self.reindex_all()

        indexed = []
        for path in sorted(kb_dir.iterdir()):
            if path.suffix.lower() in SUPPORTED_EXTENSIONS and path.is_file():
                indexed.append(self.index_file(path))
        return {"skipped": False, "indexed_count": len(indexed)}

    def copy_seed_docs_if_needed(self, source_dir: Path) -> None:
        dest = Path(settings.knowledge_base_dir)
        dest.mkdir(parents=True, exist_ok=True)
        if any(dest.iterdir()):
            return
        for path in source_dir.glob("*"):
            if path.is_file():
                shutil.copy2(path, dest / path.name)
