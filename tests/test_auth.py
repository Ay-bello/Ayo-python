import pytest
from fastapi.testclient import TestClient


def test_register_success(client: TestClient):
    response = client.post("/api/v1/auth/register", json={
        "name": "New User",
        "email": "newuser@example.com",
        "password": "newpass123"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "newuser@example.com"
    assert data["name"] == "New User"
    assert data["role"] == "user"


def test_register_duplicate_email(client: TestClient, test_user):
    response = client.post("/api/v1/auth/register", json={
        "name": "Another User",
        "email": "test@example.com",
        "password": "anotherpass123"
    })
    assert response.status_code == 409
    assert "Email already registered" in response.json()["detail"]


def test_login_success(client: TestClient, test_user):
    response = client.post("/api/v1/auth/login", json={
        "email": "test@example.com",
        "password": "testpass123"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid_credentials(client: TestClient, test_user):
    response = client.post("/api/v1/auth/login", json={
        "email": "test@example.com",
        "password": "wrongpassword"
    })
    assert response.status_code == 401
    assert "Incorrect email or password" in response.json()["detail"]


def test_login_nonexistent_user(client: TestClient):
    response = client.post("/api/v1/auth/login", json={
        "email": "nonexistent@example.com",
        "password": "password123"
    })
    assert response.status_code == 401


def test_refresh_token(client: TestClient, test_user):
    # First login to get tokens
    login_response = client.post("/api/v1/auth/login", json={
        "email": "test@example.com",
        "password": "testpass123"
    })
    refresh_token = login_response.json()["refresh_token"]

    # Use refresh token
    response = client.post("/api/v1/auth/refresh", json={
        "refresh_token": refresh_token
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data


def test_refresh_token_invalid(client: TestClient):
    response = client.post("/api/v1/auth/refresh", json={
        "refresh_token": "invalid_token"
    })
    assert response.status_code == 401


def test_logout(client: TestClient):
    response = client.post("/api/v1/auth/logout")
    assert response.status_code == 200
    assert response.json()["message"] == "Successfully logged out"