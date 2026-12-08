"""Dashboard schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class DashboardStats(BaseModel):
    total_tickets: int
    open_tickets: int
    resolved_tickets: int
    escalated_tickets: int
    resolution_rate: float
    ai_resolution_rate: float
    average_response_time_ms: float
    total_conversations: int
    pending_escalations: int


class ActivityItem(BaseModel):
    id: str
    type: str
    description: str
    timestamp: datetime
    metadata: Optional[dict] = None
