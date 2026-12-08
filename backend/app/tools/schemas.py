"""Explicit tool schemas for the support agent."""

from pydantic import BaseModel, EmailStr, Field

from app.models.ticket import TicketPriority


class LookupTicketArgs(BaseModel):
    ticket_id: str = Field(description="Ticket number such as TKT-100001")
    customer_email: EmailStr | None = Field(
        default=None,
        description="Optional email used to authorize ticket access",
    )


class CreateTicketArgs(BaseModel):
    customer_name: str = Field(min_length=2, max_length=120)
    customer_email: EmailStr
    subject: str = Field(min_length=3, max_length=255)
    description: str = Field(min_length=10)
    category: str = Field(min_length=2, max_length=100)
    priority: TicketPriority = TicketPriority.MEDIUM


class EscalateTicketArgs(BaseModel):
    ticket_id: str = Field(description="Ticket number or numeric id")
    reason: str = Field(min_length=5)
    summary: str = Field(min_length=5)
    urgency: str = Field(pattern="^(Low|Medium|High|Critical)$")


TOOL_SCHEMAS = [
    {
        "name": "lookup_ticket",
        "description": "Retrieve status and details for an existing support ticket.",
        "parameters": LookupTicketArgs.model_json_schema(),
        "requires_confirmation": False,
    },
    {
        "name": "create_ticket",
        "description": "Create a new support ticket after validating customer details.",
        "parameters": CreateTicketArgs.model_json_schema(),
        "requires_confirmation": True,
    },
    {
        "name": "escalate_ticket",
        "description": "Escalate a ticket to the human support queue.",
        "parameters": EscalateTicketArgs.model_json_schema(),
        "requires_confirmation": True,
    },
]
