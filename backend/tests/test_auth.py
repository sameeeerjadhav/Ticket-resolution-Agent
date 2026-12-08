"""Auth endpoint tests."""

from fastapi.testclient import TestClient


def test_register_and_me(client: TestClient) -> None:
    register = client.post(
        "/api/auth/register",
        json={
            "name": "New User",
            "email": "newuser@test.example",
            "password": "Password123!",
            "role": "customer",
        },
    )
    assert register.status_code == 201
    assert register.json()["email"] == "newuser@test.example"

    login = client.post(
        "/api/auth/login/json",
        json={"email": "newuser@test.example", "password": "Password123!"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["name"] == "New User"


def test_login_rejects_bad_password(client: TestClient) -> None:
    response = client.post(
        "/api/auth/login/json",
        json={"email": "customer@test.example", "password": "wrong-password"},
    )
    assert response.status_code == 401


def test_duplicate_register(client: TestClient) -> None:
    payload = {
        "name": "Test Customer",
        "email": "customer@test.example",
        "password": "Customer123!",
        "role": "customer",
    }
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 400
