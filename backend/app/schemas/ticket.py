"""Ticket and escalation schemas."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.escalation import EscalationStatus
from app.models.ticket import TicketPriority, TicketStatus


class TicketCreate(BaseModel):
    customer_name: str = Field(min_length=2, max_length=120)
    customer_email: EmailStr
    subject: str = Field(min_length=3, max_length=255)
    description: str = Field(min_length=10)
    category: str = Field(min_length=2, max_length=100)
    priority: TicketPriority = TicketPriority.MEDIUM


class TicketUpdate(BaseModel):
    status: Optional[TicketStatus] = None
    priority: Optional[TicketPriority] = None
    assigned_agent: Optional[str] = Field(default=None, max_length=120)
    category: Optional[str] = Field(default=None, max_length=100)


class TicketOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_number: str
    customer_id: int
    subject: str
    description: str
    category: str
    priority: TicketPriority
    status: TicketStatus
    assigned_agent: Optional[str]
    created_at: datetime
    updated_at: datetime
    customer_email: Optional[str] = None
    customer_name: Optional[str] = None


class EscalationCreate(BaseModel):
    reason: str = Field(min_length=5)
    summary: str = Field(min_length=5)
    urgency: str = Field(pattern="^(Low|Medium|High|Critical)$")


class EscalationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_id: int
    reason: str
    summary: str
    urgency: str
    escalation_status: EscalationStatus
    created_at: datetime
