"""Pytest fixtures for backend tests."""

from collections.abc import Generator
import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

# Use in-memory SQLite for tests before importing the app.
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["SECRET_KEY"] = "test-secret-key"
os.environ["GEMINI_API_KEY"] = ""
os.environ["DEBUG"] = "false"
os.environ["APP_ENV"] = "test"

from app.core.config import get_settings

get_settings.cache_clear()

from app.core.security import get_password_hash
from app.database.session import Base, get_db
from app.main import app
from app.models.user import User, UserRole


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()

    admin = User(
        name="Test Admin",
        email="admin@test.example",
        hashed_password=get_password_hash("Admin123!"),
        role=UserRole.ADMIN,
    )
    customer = User(
        name="Test Customer",
        email="customer@test.example",
        hashed_password=get_password_hash("Customer123!"),
        role=UserRole.CUSTOMER,
    )
    session.add_all([admin, customer])
    session.commit()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    def override_get_db() -> Generator[Session, None, None]:
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def admin_token(client: TestClient) -> str:
    response = client.post(
        "/api/auth/login/json",
        json={"email": "admin@test.example", "password": "Admin123!"},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.fixture()
def customer_token(client: TestClient) -> str:
    response = client.post(
        "/api/auth/login/json",
        json={"email": "customer@test.example", "password": "Customer123!"},
    )
    assert response.status_code == 200
    return response.json()["access_token"]
