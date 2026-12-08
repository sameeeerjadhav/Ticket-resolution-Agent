"""Seed synthetic users and support tickets for demonstration."""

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
        "name": "Alex Admin",
        "email": "admin@demo.example",
        "password": "Admin123!",
        "role": UserRole.ADMIN,
    },
    {
        "name": "Sam Agent",
        "email": "agent@demo.example",
        "password": "Agent123!",
        "role": UserRole.SUPPORT_AGENT,
    },
    {
        "name": "Casey Customer",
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
        "subject": "Cannot reset password",
        "description": "Password reset emails are not arriving after multiple attempts.",
        "category": "Account Access",
        "priority": TicketPriority.HIGH,
        "status": TicketStatus.OPEN,
        "assigned_agent": None,
    },
    {
        "ticket_number": "TKT-100002",
        "customer_email": "jordan.lee@demo.example",
        "subject": "Billing charge unclear",
        "description": "Saw an unexpected renewal charge on the last invoice.",
        "category": "Billing",
        "priority": TicketPriority.MEDIUM,
        "status": TicketStatus.IN_PROGRESS,
        "assigned_agent": "Sam Agent",
    },
    {
        "ticket_number": "TKT-100003",
        "customer_email": "taylor.morgan@demo.example",
        "subject": "Installation fails on Windows",
        "description": "Installer exits with error code E-204 during component setup.",
        "category": "Installation",
        "priority": TicketPriority.HIGH,
        "status": TicketStatus.ESCALATED,
        "assigned_agent": "Sam Agent",
    },
    {
        "ticket_number": "TKT-100004",
        "customer_email": "customer@demo.example",
        "subject": "VPN disconnects frequently",
        "description": "Corporate VPN drops every 10-15 minutes on home Wi-Fi.",
        "category": "Network",
        "priority": TicketPriority.MEDIUM,
        "status": TicketStatus.RESOLVED,
        "assigned_agent": "Sam Agent",
    },
    {
        "ticket_number": "TKT-100005",
        "customer_email": "jordan.lee@demo.example",
        "subject": "Request refund for unused seats",
        "description": "Need guidance on cancelling unused seats mid-cycle.",
        "category": "Refunds",
        "priority": TicketPriority.LOW,
        "status": TicketStatus.CLOSED,
        "assigned_agent": "Sam Agent",
    },
    {
        "ticket_number": "TKT-100006",
        "customer_email": "taylor.morgan@demo.example",
        "subject": "Email sync not updating",
        "description": "Outlook IMAP sync stalls and folders are outdated by hours.",
        "category": "Email",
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
                    reason="Complex installation failure requiring specialist review",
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
