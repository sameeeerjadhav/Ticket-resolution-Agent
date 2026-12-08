"""Chat endpoints for the support agent."""

from fastapi import APIRouter, HTTPException, Query, status

from app.agents.orchestrator import SupportAgentOrchestrator
from app.api.deps import CurrentUser, DbSession
from app.models.conversation import Conversation, Message
from app.schemas.chat import ChatRequest, ChatResponse, MessageOut

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("", response_model=ChatResponse)
def chat(payload: ChatRequest, db: DbSession, current_user: CurrentUser) -> ChatResponse:
    orchestrator = SupportAgentOrchestrator(db, current_user)
    return orchestrator.handle(payload)


@router.get("/history")
def list_history(
    db: DbSession,
    current_user: CurrentUser,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
) -> list[dict]:
    conversations = (
        db.query(Conversation)
        .filter(Conversation.user_id == current_user.id)
        .order_by(Conversation.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return [
        {
            "session_id": c.session_id,
            "created_at": c.created_at,
            "message_count": len(c.messages),
        }
        for c in conversations
    ]


@router.get("/{session_id}", response_model=list[MessageOut])
def get_session(
    session_id: str,
    db: DbSession,
    current_user: CurrentUser,
) -> list[MessageOut]:
    conversation = (
        db.query(Conversation)
        .filter(
            Conversation.session_id == session_id,
            Conversation.user_id == current_user.id,
        )
        .first()
    )
    if not conversation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")
    messages = (
        db.query(Message)
        .filter(Message.conversation_id == conversation.id)
        .order_by(Message.created_at.asc())
        .all()
    )
    return [MessageOut.model_validate(m) for m in messages]
