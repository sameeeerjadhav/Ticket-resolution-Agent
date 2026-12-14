"""Seed synthetic campus users and IT support tickets for demonstration."""

from __future__ import annotations

import logging

from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.database.session import SessionLocal, init_db
from app.models.escalation import Escalation, EscalationStatus
from app.models.ticket import Ticket, TicketPriority, TicketStatus
from app.models.user import User, UserRole

logger = logging.getLogger(__name__)

DEMO_USERS = [
    {
        "name": "Asha IT Admin",
        "email": "admin@demo.example",
        "password": "Admin123!",
        "role": UserRole.ADMIN,
    },
    {
        "name": "Sam Helpdesk",
        "email": "agent@demo.example",
        "password": "Agent123!",
        "role": UserRole.SUPPORT_AGENT,
    },
    {
        "name": "Casey Student",
        "email": "customer@demo.example",
        "password": "Customer123!",
        "role": UserRole.CUSTOMER,
    },
    {
        "name": "Jordan Lee",
        "email": "jordan.lee@demo.example",
        "password": "Customer123!",
        "role": UserRole.CUSTOMER,
    },
    {
        "name": "Taylor Morgan",
        "email": "taylor.morgan@demo.example",
        "password": "Customer123!",
        "role": UserRole.CUSTOMER,
    },
]

DEMO_TICKETS = [
    {
        "ticket_number": "TKT-100001",
        "customer_email": "customer@demo.example",
        "subject": "Cannot reset campus SSO password",
        "description": "Password reset emails from sso.northbridge.edu are not arriving.",
        "category": "SSO / Account",
        "priority": TicketPriority.HIGH,
        "status": TicketStatus.OPEN,
        "assigned_agent": None,
    },
    {
        "ticket_number": "TKT-100002",
        "customer_email": "jordan.lee@demo.example",
        "subject": "Fee payment successful but portal still due",
        "description": "Paid term fees via UPI; fees.northbridge.edu still shows outstanding dues.",
        "category": "Fees",
        "priority": TicketPriority.MEDIUM,
        "status": TicketStatus.IN_PROGRESS,
        "assigned_agent": "Sam Helpdesk",
    },
    {
        "ticket_number": "TKT-100003",
        "customer_email": "taylor.morgan@demo.example",
        "subject": "Lab software install fails with E-204",
        "description": "Course CAD package exits with E-204 during component setup on Windows laptop.",
        "category": "Lab Software",
        "priority": TicketPriority.HIGH,
        "status": TicketStatus.ESCALATED,
        "assigned_agent": "Sam Helpdesk",
    },
    {
        "ticket_number": "TKT-100004",
        "customer_email": "customer@demo.example",
        "subject": "Hostel Wi-Fi disconnects frequently",
        "description": "NB-Student drops every 10-15 minutes in Hostel Block C, Room 214.",
        "category": "Campus Wi-Fi",
        "priority": TicketPriority.MEDIUM,
        "status": TicketStatus.RESOLVED,
        "assigned_agent": "Sam Helpdesk",
    },
    {
        "ticket_number": "TKT-100005",
        "customer_email": "jordan.lee@demo.example",
        "subject": "Hall ticket not generating",
        "description": "Exam registration submitted and fees cleared, but hall ticket download fails.",
        "category": "Exams",
        "priority": TicketPriority.HIGH,
        "status": TicketStatus.CLOSED,
        "assigned_agent": "Sam Helpdesk",
    },
    {
        "ticket_number": "TKT-100006",
        "customer_email": "taylor.morgan@demo.example",
        "subject": "LMS courses missing after registration",
        "description": "Registered for CSE301 and CSE310 but LMS shows no courses after 6 hours.",
        "category": "LMS",
        "priority": TicketPriority.MEDIUM,
        "status": TicketStatus.OPEN,
        "assigned_agent": None,
    },
]


def seed_users(db: Session) -> dict[str, User]:
    users_by_email: dict[str, User] = {}
    for item in DEMO_USERS:
        user = db.query(User).filter(User.email == item["email"]).first()
        if not user:
            user = User(
                name=item["name"],
                email=item["email"],
                hashed_password=get_password_hash(item["password"]),
                role=item["role"],
            )
            db.add(user)
            db.flush()
            logger.info("Created user %s", item["email"])
        else:
            # Keep demo personas in sync when seed data is updated.
            if user.name != item["name"] or user.role != item["role"]:
                user.name = item["name"]
                user.role = item["role"]
                logger.info("Updated demo user %s", item["email"])
        users_by_email[item["email"]] = user
    db.commit()
    return users_by_email


def seed_tickets(db: Session, users_by_email: dict[str, User]) -> None:
    for item in DEMO_TICKETS:
        existing = (
            db.query(Ticket).filter(Ticket.ticket_number == item["ticket_number"]).first()
        )
        if existing:
            continue

        customer = users_by_email[item["customer_email"]]
        ticket = Ticket(
            ticket_number=item["ticket_number"],
            customer_id=customer.id,
            subject=item["subject"],
            description=item["description"],
            category=item["category"],
            priority=item["priority"],
            status=item["status"],
            assigned_agent=item["assigned_agent"],
        )
        db.add(ticket)
        db.flush()

        if item["status"] == TicketStatus.ESCALATED:
            db.add(
                Escalation(
                    ticket_id=ticket.id,
                    reason="Complex lab software failure requiring specialist review",
                    summary=item["description"],
                    urgency="High",
                    escalation_status=EscalationStatus.PENDING,
                )
            )
        logger.info("Created ticket %s", item["ticket_number"])
    db.commit()


def run_seed() -> None:
    init_db()
    db = SessionLocal()
    try:
        users = seed_users(db)
        seed_tickets(db, users)
        logger.info("Seed completed successfully")
    finally:
        db.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run_seed()
