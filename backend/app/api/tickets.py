"""Ticket management endpoints."""

from typing import Optional

from fastapi import APIRouter, HTTPException, Query, status

from app.api.deps import AgentOrAdmin, CurrentUser, DbSession
from app.models.ticket import TicketPriority, TicketStatus
from app.schemas.ticket import EscalationCreate, EscalationOut, TicketCreate, TicketOut, TicketUpdate
from app.services.ticket_service import TicketService

router = APIRouter(prefix="/tickets", tags=["Tickets"])


def _to_ticket_out(ticket) -> TicketOut:
    data = TicketOut.model_validate(ticket)
    if ticket.customer:
        data.customer_email = ticket.customer.email
        data.customer_name = ticket.customer.name
    return data


@router.get("", response_model=list[TicketOut])
def list_tickets(
    db: DbSession,
    current_user: CurrentUser,
    status_filter: Optional[TicketStatus] = Query(default=None, alias="status"),
    priority: Optional[TicketPriority] = None,
    search: Optional[str] = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
) -> list[TicketOut]:
    service = TicketService(db)
    tickets = service.list_tickets(
        requester=current_user,
        status=status_filter,
        priority=priority,
        search=search,
        skip=skip,
        limit=limit,
    )
    return [_to_ticket_out(t) for t in tickets]


@router.get("/{ticket_id}", response_model=TicketOut)
def get_ticket(ticket_id: int, db: DbSession, current_user: CurrentUser) -> TicketOut:
    service = TicketService(db)
    try:
        ticket = service.get_ticket(ticket_id=ticket_id, requester=current_user)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
    return _to_ticket_out(ticket)


@router.post("", response_model=TicketOut, status_code=status.HTTP_201_CREATED)
def create_ticket(
    payload: TicketCreate,
    db: DbSession,
    current_user: CurrentUser,
) -> TicketOut:
    service = TicketService(db)
    ticket = service.create_ticket(payload, created_by=current_user)
    ticket = service.get_ticket(ticket_id=ticket.id)
    return _to_ticket_out(ticket)


@router.patch("/{ticket_id}", response_model=TicketOut)
def update_ticket(
    ticket_id: int,
    payload: TicketUpdate,
    db: DbSession,
    _: AgentOrAdmin,
) -> TicketOut:
    service = TicketService(db)
    try:
        ticket = service.update_ticket(ticket_id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    ticket = service.get_ticket(ticket_id=ticket.id)
    return _to_ticket_out(ticket)


@router.post("/{ticket_id}/escalate", response_model=EscalationOut)
def escalate_ticket(
    ticket_id: int,
    payload: EscalationCreate,
    db: DbSession,
    current_user: CurrentUser,
) -> EscalationOut:
    service = TicketService(db)
    try:
        # Customers may escalate only their own tickets.
        ticket = service.get_ticket(ticket_id=ticket_id, requester=current_user)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")

    try:
        escalation = service.escalate_ticket(ticket_id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return EscalationOut.model_validate(escalation)
