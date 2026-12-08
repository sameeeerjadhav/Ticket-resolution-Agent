"""Ticket endpoint tests."""

from fastapi.testclient import TestClient


def test_create_and_list_tickets(client: TestClient, customer_token: str) -> None:
    headers = {"Authorization": f"Bearer {customer_token}"}
    create = client.post(
        "/api/tickets",
        headers=headers,
        json={
            "customer_name": "Test Customer",
            "customer_email": "customer@test.example",
            "subject": "Need help with login",
            "description": "I cannot sign in after resetting my password twice.",
            "category": "Account Access",
            "priority": "High",
        },
    )
    assert create.status_code == 201
    body = create.json()
    assert body["subject"] == "Need help with login"
    assert body["ticket_number"].startswith("TKT-")

    listing = client.get("/api/tickets", headers=headers)
    assert listing.status_code == 200
    assert len(listing.json()) >= 1


def test_customer_cannot_update_ticket(
    client: TestClient,
    customer_token: str,
    admin_token: str,
) -> None:
    create = client.post(
        "/api/tickets",
        headers={"Authorization": f"Bearer {customer_token}"},
        json={
            "customer_name": "Test Customer",
            "customer_email": "customer@test.example",
            "subject": "Escalate later",
            "description": "This ticket will be used for update permission checks.",
            "category": "General",
            "priority": "Low",
        },
    )
    ticket_id = create.json()["id"]

    denied = client.patch(
        f"/api/tickets/{ticket_id}",
        headers={"Authorization": f"Bearer {customer_token}"},
        json={"status": "In Progress"},
    )
    assert denied.status_code == 403

    allowed = client.patch(
        f"/api/tickets/{ticket_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"status": "In Progress"},
    )
    assert allowed.status_code == 200
    assert allowed.json()["status"] == "In Progress"


def test_escalate_ticket(client: TestClient, customer_token: str) -> None:
    headers = {"Authorization": f"Bearer {customer_token}"}
    create = client.post(
        "/api/tickets",
        headers=headers,
        json={
            "customer_name": "Test Customer",
            "customer_email": "customer@test.example",
            "subject": "Need human help",
            "description": "AI could not resolve a complex billing dispute for this account.",
            "category": "Billing",
            "priority": "High",
        },
    )
    ticket_id = create.json()["id"]

    escalate = client.post(
        f"/api/tickets/{ticket_id}/escalate",
        headers=headers,
        json={
            "reason": "Customer requested human review",
            "summary": "Billing dispute requires specialist",
            "urgency": "High",
        },
    )
    assert escalate.status_code == 200
    assert escalate.json()["urgency"] == "High"

    ticket = client.get(f"/api/tickets/{ticket_id}", headers=headers)
    assert ticket.json()["status"] == "Escalated"


def test_dashboard_requires_agent(client: TestClient, customer_token: str, admin_token: str) -> None:
    denied = client.get(
        "/api/dashboard/stats",
        headers={"Authorization": f"Bearer {customer_token}"},
    )
    assert denied.status_code == 403

    ok = client.get(
        "/api/dashboard/stats",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert ok.status_code == 200
    assert "total_tickets" in ok.json()
