"""Dashboard statistics endpoints."""

from fastapi import APIRouter
from sqlalchemy import func

from app.api.deps import AgentOrAdmin, DbSession
from app.models.ai_log import AIInteractionLog
from app.models.conversation import Conversation
from app.models.escalation import Escalation, EscalationStatus
from app.models.ticket import Ticket, TicketStatus
from app.schemas.dashboard import ActivityItem, DashboardStats

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats", response_model=DashboardStats)
def get_stats(db: DbSession, _: AgentOrAdmin) -> DashboardStats:
    total = db.query(func.count(Ticket.id)).scalar() or 0
    open_count = (
        db.query(func.count(Ticket.id))
        .filter(Ticket.status.in_([TicketStatus.OPEN, TicketStatus.IN_PROGRESS]))
        .scalar()
        or 0
    )
    resolved = (
        db.query(func.count(Ticket.id))
        .filter(Ticket.status.in_([TicketStatus.RESOLVED, TicketStatus.CLOSED]))
        .scalar()
        or 0
    )
    escalated = (
        db.query(func.count(Ticket.id)).filter(Ticket.status == TicketStatus.ESCALATED).scalar()
        or 0
    )
    pending_escalations = (
        db.query(func.count(Escalation.id))
        .filter(Escalation.escalation_status == EscalationStatus.PENDING)
        .scalar()
        or 0
    )
    conversations = db.query(func.count(Conversation.id)).scalar() or 0
    avg_latency = db.query(func.avg(AIInteractionLog.latency_ms)).scalar() or 0.0
    escalated_logs = (
        db.query(func.count(AIInteractionLog.id))
        .filter(AIInteractionLog.was_escalated.is_(True))
        .scalar()
        or 0
    )
    total_logs = db.query(func.count(AIInteractionLog.id)).scalar() or 0

    resolution_rate = (resolved / total) if total else 0.0
    ai_resolution_rate = (
        ((total_logs - escalated_logs) / total_logs) if total_logs else 0.0
    )

    return DashboardStats(
        total_tickets=total,
        open_tickets=open_count,
        resolved_tickets=resolved,
        escalated_tickets=escalated,
        resolution_rate=round(resolution_rate, 3),
        ai_resolution_rate=round(ai_resolution_rate, 3),
        average_response_time_ms=round(float(avg_latency), 2),
        total_conversations=conversations,
        pending_escalations=pending_escalations,
    )


@router.get("/activity", response_model=list[ActivityItem])
def get_activity(db: DbSession, _: AgentOrAdmin) -> list[ActivityItem]:
    items: list[ActivityItem] = []

    tickets = db.query(Ticket).order_by(Ticket.created_at.desc()).limit(10).all()
    for ticket in tickets:
        items.append(
            ActivityItem(
                id=f"ticket-{ticket.id}",
                type="ticket",
                description=f"{ticket.ticket_number}: {ticket.subject} [{ticket.status.value}]",
                timestamp=ticket.created_at,
                metadata={"priority": ticket.priority.value, "category": ticket.category},
            )
        )

    escalations = db.query(Escalation).order_by(Escalation.created_at.desc()).limit(10).all()
    for esc in escalations:
        items.append(
            ActivityItem(
                id=f"escalation-{esc.id}",
                type="escalation",
                description=f"Escalation for ticket #{esc.ticket_id}: {esc.urgency}",
                timestamp=esc.created_at,
                metadata={"status": esc.escalation_status.value},
            )
        )

    items.sort(key=lambda x: x.timestamp, reverse=True)
    return items[:20]
