"""
Pytest Configuration and Fixtures
Provides common fixtures for all tests.
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.infrastructure.db.base import Base
from app.infrastructure.fastapi_app import create_app
from app.infrastructure.db.session import get_session


# Test database (in-memory SQLite)
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """
    Create a fresh database session for each test.
    """
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """
    Create a test client with database session dependency override.
    """
    def override_get_session():
        try:
            yield db_session
        finally:
            pass

    app = create_app()
    app.dependency_overrides[get_session] = override_get_session

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def sample_question_data():
    """Sample question data for testing"""
    return {
        "content": "What is 2 + 2?",
        "subject": "Math",
        "topic": "Arithmetic",
        "grade_level": 1,
        "difficulty": "easy",
        "type": "MCQ",
        "answers": [
            {"content": "3", "is_correct": False},
            {"content": "4", "is_correct": True},
            {"content": "5", "is_correct": False},
        ]
    }


@pytest.fixture
def sample_user_data():
    """Sample user data for testing"""
    return {
        "email": "test@example.com",
        "name": "Test User",
        "password": "Test123!@#",
        "role": "TEACHER"
    }


@pytest.fixture
def auth_headers(client, sample_user_data):
    """
    Create a user and return auth headers for authenticated requests.
    """
    # Register user
    response = client.post("/api/auth/register", json=sample_user_data)
    assert response.status_code in [200, 201]

    # Login
    login_response = client.post("/api/auth/login", json={
        "email": sample_user_data["email"],
        "password": sample_user_data["password"]
    })
    assert login_response.status_code == 200

    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
