import pytest
from fastapi.testclient import TestClient
from datetime import datetime, timedelta


def test_create_booking_success(client: TestClient, user_token, test_service):
    headers = {"Authorization": f"Bearer {user_token}"}
    start_time = datetime.utcnow() + timedelta(days=1)
    end_time = start_time + timedelta(hours=1)

    response = client.post("/api/v1/bookings", json={
        "service_id": test_service.id,
        "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat()
    }, headers=headers)

    assert response.status_code == 201
    data = response.json()
    assert data["service_id"] == test_service.id
    assert data["status"] == "pending"


def test_create_booking_conflict(client: TestClient, user_token, test_service):
    headers = {"Authorization": f"Bearer {user_token}"}
    start_time = datetime.utcnow() + timedelta(days=1)
    end_time = start_time + timedelta(hours=1)

    # Create first booking
    client.post("/api/v1/bookings", json={
        "service_id": test_service.id,
        "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat()
    }, headers=headers)

    # Try to create conflicting booking
    conflicting_start = start_time + timedelta(minutes=30)
    conflicting_end = conflicting_start + timedelta(hours=1)

    response = client.post("/api/v1/bookings", json={
        "service_id": test_service.id,
        "start_time": conflicting_start.isoformat(),
        "end_time": conflicting_end.isoformat()
    }, headers=headers)

    assert response.status_code == 409
    assert "conflict" in response.json()["detail"].lower()


def test_create_booking_unauthorized(client: TestClient, test_service):
    start_time = datetime.utcnow() + timedelta(days=1)
    end_time = start_time + timedelta(hours=1)

    response = client.post("/api/v1/bookings", json={
        "service_id": test_service.id,
        "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat()
    })

    assert response.status_code == 401


def test_get_bookings(client: TestClient, user_token):
    headers = {"Authorization": f"Bearer {user_token}"}
    response = client.get("/api/v1/bookings", headers=headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_booking_by_id(client: TestClient, user_token, test_service):
    headers = {"Authorization": f"Bearer {user_token}"}
    start_time = datetime.utcnow() + timedelta(days=1)
    end_time = start_time + timedelta(hours=1)

    # Create booking
    create_response = client.post("/api/v1/bookings", json={
        "service_id": test_service.id,
        "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat()
    }, headers=headers)

    booking_id = create_response.json()["id"]

    # Get booking
    response = client.get(f"/api/v1/bookings/{booking_id}", headers=headers)
    assert response.status_code == 200
    assert response.json()["id"] == booking_id


def test_update_booking_status_user_cancellation(client: TestClient, user_token, test_service):
    headers = {"Authorization": f"Bearer {user_token}"}
    start_time = datetime.utcnow() + timedelta(days=1)
    end_time = start_time + timedelta(hours=1)

    # Create booking
    create_response = client.post("/api/v1/bookings", json={
        "service_id": test_service.id,
        "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat()
    }, headers=headers)

    booking_id = create_response.json()["id"]

    # Cancel booking
    response = client.patch(f"/api/v1/bookings/{booking_id}", json={
        "status": "cancelled"
    }, headers=headers)

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"