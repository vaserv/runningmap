"""Authentication API tests."""
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.database import init_db, get_db_session, User
from app.database.repository import SQLAlchemyUserRepository
from app.auth import hash_password


@pytest.fixture
def client():
    """Create test client with database."""
    init_db()
    yield TestClient(app)


@pytest.fixture
def test_user():
    """Create a test user."""
    session = get_db_session()
    repo = SQLAlchemyUserRepository(session)
    # Clean up any existing test user
    existing = repo.get_by_email("test@example.com")
    if existing:
        session.delete(existing)
        session.commit()

    password_hash = hash_password("testpassword123")
    user = repo.create(email="test@example.com", password_hash=password_hash)
    session.close()
    return user


def test_register_success(client):
    """Test successful user registration."""
    response = client.post("/api/auth/register", json={
        "email": "newuser@example.com",
        "password": "securepassword123"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["access_token"]
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == "newuser@example.com"
    assert data["user"]["is_active"] is True


def test_register_duplicate_email(client, test_user):
    """Test registration with duplicate email."""
    response = client.post("/api/auth/register", json={
        "email": "test@example.com",
        "password": "password123"
    })
    assert response.status_code == 409
    assert "already registered" in response.json()["detail"]


def test_register_invalid_email(client):
    """Test registration with invalid email format."""
    response = client.post("/api/auth/register", json={
        "email": "not-an-email",
        "password": "password123"
    })
    assert response.status_code == 422  # Pydantic validation error


def test_login_success(client, test_user):
    """Test successful login."""
    response = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "testpassword123"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["access_token"]
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == "test@example.com"


def test_login_wrong_password(client, test_user):
    """Test login with wrong password."""
    response = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "wrongpassword"
    })
    assert response.status_code == 401
    assert "Invalid email or password" in response.json()["detail"]


def test_login_nonexistent_user(client):
    """Test login with non-existent user."""
    response = client.post("/api/auth/login", json={
        "email": "nonexistent@example.com",
        "password": "password123"
    })
    assert response.status_code == 401
    assert "Invalid email or password" in response.json()["detail"]


def test_get_current_user_success(client, test_user):
    """Test getting current user info with valid token."""
    # First login to get token
    login_response = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "testpassword123"
    })
    token = login_response.json()["access_token"]

    # Use token to get current user
    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["id"] == test_user.id


def test_get_current_user_missing_token(client):
    """Test getting current user without token."""
    response = client.get("/api/auth/me")
    assert response.status_code == 401
    assert "Missing or invalid authorization header" in response.json()["detail"]


def test_get_current_user_invalid_token(client):
    """Test getting current user with invalid token."""
    response = client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer invalid.token.here"}
    )
    assert response.status_code == 401
    assert "Invalid or expired token" in response.json()["detail"]


def test_get_current_user_malformed_header(client):
    """Test getting current user with malformed auth header."""
    response = client.get(
        "/api/auth/me",
        headers={"Authorization": "InvalidHeader token"}
    )
    assert response.status_code == 401


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
