"""Ticket management service."""

from datetime import datetime, timezone
import secrets
import string

from sqlalchemy.orm import Session, joinedload

from app.core.security import get_password_hash
from app.models.escalation import Escalation, EscalationStatus
from app.models.ticket import Ticket, TicketPriority, TicketStatus
from app.models.user import User, UserRole
from app.schemas.ticket import EscalationCreate, TicketCreate, TicketUpdate


def generate_ticket_number() -> str:
    suffix = "".join(secrets.choice(string.digits) for _ in range(6))
    return f"TKT-{suffix}"


class TicketService:
    def __init__(self, db: Session):
        self.db = db

    def _get_or_create_customer(self, name: str, email: str) -> User:
        user = self.db.query(User).filter(User.email == email.lower()).first()
        if user:
            return user
        user = User(
            name=name.strip(),
            email=email.lower(),
            hashed_password=get_password_hash(secrets.token_urlsafe(16)),
            role=UserRole.CUSTOMER,
        )
        self.db.add(user)
        self.db.flush()
        return user

    def create_ticket(self, payload: TicketCreate, created_by: User | None = None) -> Ticket:
        customer = (
            created_by
            if created_by and created_by.role == UserRole.CUSTOMER
            else self._get_or_create_customer(payload.customer_name, payload.customer_email)
        )

        ticket = Ticket(
            ticket_number=generate_ticket_number(),
            customer_id=customer.id,
            subject=payload.subject.strip(),
            description=payload.description.strip(),
            category=payload.category.strip(),
            priority=payload.priority,
            status=TicketStatus.OPEN,
            assigned_agent=None,
        )
        self.db.add(ticket)
        self.db.commit()
        self.db.refresh(ticket)
        return ticket

    def get_ticket(
        self,
        ticket_id: int | None = None,
        ticket_number: str | None = None,
        requester: User | None = None,
    ) -> Ticket | None:
        query = self.db.query(Ticket).options(joinedload(Ticket.customer))
        if ticket_id is not None:
            query = query.filter(Ticket.id == ticket_id)
        if ticket_number is not None:
            query = query.filter(Ticket.ticket_number == ticket_number.upper())

        ticket = query.first()
        if not ticket:
            return None

        if requester and requester.role == UserRole.CUSTOMER:
            if ticket.customer_id != requester.id:
                raise PermissionError("Not authorized to view this ticket")
        return ticket

    def list_tickets(
        self,
        requester: User,
        status: TicketStatus | None = None,
        priority: TicketPriority | None = None,
        search: str | None = None,
        skip: int = 0,
        limit: int = 50,
    ) -> list[Ticket]:
        query = self.db.query(Ticket).options(joinedload(Ticket.customer))

        if requester.role == UserRole.CUSTOMER:
            query = query.filter(Ticket.customer_id == requester.id)

        if status:
            query = query.filter(Ticket.status == status)
        if priority:
            query = query.filter(Ticket.priority == priority)
        if search:
            like = f"%{search}%"
            query = query.filter(
                (Ticket.subject.ilike(like))
                | (Ticket.ticket_number.ilike(like))
                | (Ticket.description.ilike(like))
            )

        return (
            query.order_by(Ticket.created_at.desc())
            .offset(skip)
            .limit(min(limit, 100))
            .all()
        )

    def update_ticket(self, ticket_id: int, payload: TicketUpdate) -> Ticket:
        ticket = self.db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if not ticket:
            raise ValueError("Ticket not found")

        data = payload.model_dump(exclude_unset=True)
        for key, value in data.items():
            setattr(ticket, key, value)
        ticket.updated_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(ticket)
        return ticket

    def escalate_ticket(
        self,
        ticket_id: int,
        payload: EscalationCreate,
    ) -> Escalation:
        ticket = self.db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if not ticket:
            raise ValueError("Ticket not found")

        escalation = Escalation(
            ticket_id=ticket.id,
            reason=payload.reason.strip(),
            summary=payload.summary.strip(),
            urgency=payload.urgency,
            escalation_status=EscalationStatus.PENDING,
        )
        ticket.status = TicketStatus.ESCALATED
        ticket.updated_at = datetime.now(timezone.utc)
        self.db.add(escalation)
        self.db.commit()
        self.db.refresh(escalation)
        return escalation

    def lookup_by_number(
        self,
        ticket_number: str,
        customer_email: str | None = None,
        requester: User | None = None,
    ) -> Ticket | None:
        ticket = (
            self.db.query(Ticket)
            .options(joinedload(Ticket.customer))
            .filter(Ticket.ticket_number == ticket_number.upper())
            .first()
        )
        if not ticket:
            return None

        if requester:
            # Students may only see their own tickets; helpdesk agents and admins
            # can look up any ticket (the customer_email hint must not block them).
            if requester.role == UserRole.CUSTOMER and ticket.customer_id != requester.id:
                raise PermissionError("Not authorized to view this ticket")
        elif customer_email:
            if ticket.customer.email.lower() != customer_email.lower():
                raise PermissionError("Not authorized to view this ticket")

        return ticket
