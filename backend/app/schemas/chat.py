"""Chat request/response schemas."""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class Citation(BaseModel):
    document_id: Optional[str] = None
    document_name: str
    chunk_id: Optional[str] = None
    page_number: Optional[int] = None
    excerpt: str
    score: float = 0.0


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    session_id: Optional[str] = None
    confirm_action: bool = False
    pending_tool: Optional[dict[str, Any]] = None


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    citations: list[Citation] = Field(default_factory=list)
    confidence: float = 0.0
    needs_escalation: bool = False
    retrieved_documents: list[Citation] = Field(default_factory=list)
    tool_used: Optional[str] = None
    tool_result: Optional[dict[str, Any]] = None
    requires_confirmation: bool = False
    pending_tool: Optional[dict[str, Any]] = None
    latency_ms: float = 0.0


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    role: str
    content: str
    created_at: datetime
