"""Validated tool execution — LLM never touches the database directly."""

from __future__ import annotations

import logging
from typing import Any

from sqlalchemy.orm import Session

from app.models.ticket import Ticket
from app.models.user import User
from app.schemas.ticket import EscalationCreate, TicketCreate
from app.services.ticket_service import TicketService
from app.tools.schemas import (
    TOOL_SCHEMAS,
    CreateTicketArgs,
    EscalateTicketArgs,
    LookupTicketArgs,
)

logger = logging.getLogger(__name__)

__all__ = ["TOOL_SCHEMAS", "ToolExecutor"]


class ToolExecutor:
    def __init__(self, db: Session, current_user: User):
        self.db = db
        self.current_user = current_user
        self.tickets = TicketService(db)

    def execute(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        handlers = {
            "lookup_ticket": self._lookup_ticket,
            "create_ticket": self._create_ticket,
            "escalate_ticket": self._escalate_ticket,
        }
        handler = handlers.get(name)
        if not handler:
            return {"success": False, "error": f"Unknown tool: {name}"}
        try:
            return handler(arguments)
        except PermissionError as exc:
            return {"success": False, "error": str(exc)}
        except ValueError as exc:
            return {"success": False, "error": str(exc)}
        except Exception as exc:  # noqa: BLE001
            logger.exception("Tool %s failed", name)
            return {"success": False, "error": f"Tool failed safely: {exc.__class__.__name__}"}

    def _lookup_ticket(self, arguments: dict[str, Any]) -> dict[str, Any]:
        args = LookupTicketArgs.model_validate(arguments)
        ticket = self._resolve_ticket(args.ticket_id, args.customer_email)
        if not ticket:
            return {"success": False, "error": "Ticket not found"}
        return {
            "success": True,
            "ticket": {
                "ticket_number": ticket.ticket_number,
                "status": ticket.status.value,
                "priority": ticket.priority.value,
                "category": ticket.category,
                "subject": ticket.subject,
                "created_at": ticket.created_at.isoformat(),
                "assigned_agent": ticket.assigned_agent,
            },
        }

    def _create_ticket(self, arguments: dict[str, Any]) -> dict[str, Any]:
        args = CreateTicketArgs.model_validate(arguments)
        payload = TicketCreate(**args.model_dump())
        ticket = self.tickets.create_ticket(payload, created_by=self.current_user)
        return {
            "success": True,
            "message": "Ticket created successfully",
            "ticket_number": ticket.ticket_number,
            "ticket_id": ticket.id,
            "status": ticket.status.value,
        }

    def _escalate_ticket(self, arguments: dict[str, Any]) -> dict[str, Any]:
        args = EscalateTicketArgs.model_validate(arguments)
        ticket = self._resolve_ticket(args.ticket_id)
        if not ticket:
            return {"success": False, "error": "Ticket not found"}
        escalation = self.tickets.escalate_ticket(
            ticket.id,
            EscalationCreate(
                reason=args.reason,
                summary=args.summary,
                urgency=args.urgency,
            ),
        )
        return {
            "success": True,
            "message": "Ticket escalated to human support",
            "ticket_number": ticket.ticket_number,
            "escalation_id": escalation.id,
            "urgency": escalation.urgency,
            "status": ticket.status.value,
        }

    def _resolve_ticket(
        self,
        ticket_ref: str,
        customer_email: str | None = None,
    ) -> Ticket | None:
        if ticket_ref.isdigit():
            return self.tickets.get_ticket(
                ticket_id=int(ticket_ref),
                requester=self.current_user,
            )
        return self.tickets.lookup_by_number(
            ticket_number=ticket_ref,
            customer_email=customer_email,
            requester=self.current_user,
        )
