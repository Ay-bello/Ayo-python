import pytest
from fastapi.testclient import TestClient


def test_get_current_user_profile(client: TestClient, user_token):
    headers = {"Authorization": f"Bearer {user_token}"}
    response = client.get("/api/v1/me", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["name"] == "Test User"


def test_get_current_user_profile_unauthorized(client: TestClient):
    response = client.get("/api/v1/me")
    assert response.status_code == 401


def test_update_current_user_profile(client: TestClient, user_token):
    headers = {"Authorization": f"Bearer {user_token}"}
    response = client.patch("/api/v1/me",
        json={"name": "Updated Name"},
        headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Name"


def test_update_user_profile_duplicate_email(client: TestClient, user_token, test_admin):
    headers = {"Authorization": f"Bearer {user_token}"}
    response = client.patch("/api/v1/me",
        json={"email": "admin@example.com"},
        headers=headers
    )
    assert response.status_code == 409


def test_update_user_profile_unauthorized(client: TestClient):
    response = client.patch("/api/v1/me", json={"name": "Should Fail"})
    assert response.status_code == 401