import pytest
from fastapi.testclient import TestClient


def test_get_services_public(client: TestClient):
    response = client.get("/api/v1/services")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_service_by_id(client: TestClient, test_service):
    response = client.get(f"/api/v1/services/{test_service.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_service.id
    assert data["title"] == test_service.title


def test_get_nonexistent_service(client: TestClient):
    response = client.get("/api/v1/services/999")
    assert response.status_code == 404


def test_create_service_admin(client: TestClient, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    response = client.post("/api/v1/services", json={
        "title": "New Service",
        "description": "A new service",
        "price": 150.00,
        "duration_minutes": 90
    }, headers=headers)

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "New Service"
    assert float(data["price"]) == 150.00


def test_create_service_user_forbidden(client: TestClient, user_token):
    headers = {"Authorization": f"Bearer {user_token}"}
    response = client.post("/api/v1/services", json={
        "title": "Should Fail",
        "description": "This should fail",
        "price": 100.00,
        "duration_minutes": 60
    }, headers=headers)

    assert response.status_code == 403


def test_create_service_unauthorized(client: TestClient):
    response = client.post("/api/v1/services", json={
        "title": "Should Fail",
        "description": "This should fail",
        "price": 100.00,
        "duration_minutes": 60
    })

    assert response.status_code == 401


def test_update_service_admin(client: TestClient, admin_token, test_service):
    headers = {"Authorization": f"Bearer {admin_token}"}
    response = client.patch(f"/api/v1/services/{test_service.id}", json={
        "title": "Updated Service",
        "price": 120.00
    }, headers=headers)

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Service"
    assert float(data["price"]) == 120.00


def test_update_service_user_forbidden(client: TestClient, user_token, test_service):
    headers = {"Authorization": f"Bearer {user_token}"}
    response = client.patch(f"/api/v1/services/{test_service.id}", json={
        "title": "Should Fail"
    }, headers=headers)

    assert response.status_code == 403


def test_delete_service_admin(client: TestClient, admin_token, test_service):
    headers = {"Authorization": f"Bearer {admin_token}"}
    response = client.delete(f"/api/v1/services/{test_service.id}", headers=headers)
    assert response.status_code == 204


def test_delete_service_user_forbidden(client: TestClient, user_token, test_service):
    headers = {"Authorization": f"Bearer {user_token}"}
    response = client.delete(f"/api/v1/services/{test_service.id}", headers=headers)
    assert response.status_code == 403


def test_service_filtering(client: TestClient, db):
    from app.models import Service

    # Create test services
    services = [
        Service(title="Cheap Service", price=50.00, duration_minutes=30, is_active=True),
        Service(title="Expensive Service", price=200.00, duration_minutes=120, is_active=True),
        Service(title="Inactive Service", price=100.00, duration_minutes=60, is_active=False),
    ]
    for service in services:
        db.add(service)
    db.commit()

    # Test price filtering
    response = client.get("/api/v1/services?price_min=100")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2  # Only services >= 100

    # Test search filtering
    response = client.get("/api/v1/services?q=expensive")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert "expensive" in data[0]["title"].lower()

    # Test active filtering
    response = client.get("/api/v1/services?active=false")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["is_active"] is False