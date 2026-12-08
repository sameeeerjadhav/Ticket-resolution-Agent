"""Knowledge base management endpoints."""

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.api.deps import AgentOrAdmin, DbSession
from app.schemas.knowledge import KnowledgeDocumentOut
from app.services.knowledge_service import KnowledgeService

router = APIRouter(prefix="/knowledge", tags=["Knowledge Base"])


@router.get("", response_model=list[KnowledgeDocumentOut])
def list_knowledge(db: DbSession, _: AgentOrAdmin) -> list[KnowledgeDocumentOut]:
    service = KnowledgeService(db)
    return [KnowledgeDocumentOut.model_validate(doc) for doc in service.list_documents()]


@router.post("/upload", response_model=KnowledgeDocumentOut, status_code=status.HTTP_201_CREATED)
async def upload_knowledge(
    db: DbSession,
    _: AgentOrAdmin,
    file: UploadFile = File(...),
) -> KnowledgeDocumentOut:
    service = KnowledgeService(db)
    try:
        document = await service.upload_document(file)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return KnowledgeDocumentOut.model_validate(document)


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_knowledge(document_id: int, db: DbSession, _: AgentOrAdmin) -> None:
    service = KnowledgeService(db)
    try:
        service.delete_document(document_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post("/reindex")
def reindex_knowledge(db: DbSession, _: AgentOrAdmin) -> dict:
    service = KnowledgeService(db)
    try:
        return service.reindex_all()
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
