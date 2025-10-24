import pytest
from fastapi.testclient import TestClient
from datetime import datetime, timedelta


def test_create_review_success(client: TestClient, user_token, test_service, db):
    from app.models import Booking
    from app.models.booking import BookingStatus

    headers = {"Authorization": f"Bearer {user_token}"}

    # Create a completed booking first
    booking = Booking(
        user_id=1,  # test_user id
        service_id=test_service.id,
        start_time=datetime.utcnow() - timedelta(days=1),
        end_time=datetime.utcnow() - timedelta(hours=23),
        status=BookingStatus.COMPLETED
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)

    response = client.post("/api/v1/reviews", json={
        "booking_id": booking.id,
        "rating": 5,
        "comment": "Excellent service!"
    }, headers=headers)

    assert response.status_code == 201
    data = response.json()
    assert data["rating"] == 5
    assert data["comment"] == "Excellent service!"


def test_create_review_booking_not_completed(client: TestClient, user_token, test_service, db):
    from app.models import Booking
    from app.models.booking import BookingStatus

    headers = {"Authorization": f"Bearer {user_token}"}

    # Create a pending booking
    booking = Booking(
        user_id=1,  # test_user id
        service_id=test_service.id,
        start_time=datetime.utcnow() + timedelta(days=1),
        end_time=datetime.utcnow() + timedelta(days=1, hours=1),
        status=BookingStatus.PENDING
    )
    db.add(booking)
    db.commit()

    response = client.post("/api/v1/reviews", json={
        "booking_id": booking.id,
        "rating": 5,
        "comment": "Should fail"
    }, headers=headers)

    assert response.status_code == 409


def test_create_review_duplicate(client: TestClient, user_token, test_service, db):
    from app.models import Booking, Review
    from app.models.booking import BookingStatus

    headers = {"Authorization": f"Bearer {user_token}"}

    # Create a completed booking
    booking = Booking(
        user_id=1,
        service_id=test_service.id,
        start_time=datetime.utcnow() - timedelta(days=1),
        end_time=datetime.utcnow() - timedelta(hours=23),
        status=BookingStatus.COMPLETED
    )
    db.add(booking)
    db.commit()

    # Create first review
    response = client.post("/api/v1/reviews", json={
        "booking_id": booking.id,
        "rating": 5,
        "comment": "First review"
    }, headers=headers)
    assert response.status_code == 201

    # Try to create duplicate review
    response = client.post("/api/v1/reviews", json={
        "booking_id": booking.id,
        "rating": 3,
        "comment": "Should fail"
    }, headers=headers)
    assert response.status_code == 409


def test_update_review(client: TestClient, user_token, test_service, db):
    from app.models import Booking, Review
    from app.models.booking import BookingStatus

    headers = {"Authorization": f"Bearer {user_token}"}

    # Create completed booking and review
    booking = Booking(
        user_id=1,
        service_id=test_service.id,
        start_time=datetime.utcnow() - timedelta(days=1),
        end_time=datetime.utcnow() - timedelta(hours=23),
        status=BookingStatus.COMPLETED
    )
    db.add(booking)
    db.commit()

    review = Review(
        booking_id=booking.id,
        user_id=1,
        service_id=test_service.id,
        rating=3,
        comment="Original comment"
    )
    db.add(review)
    db.commit()

    # Update review
    response = client.patch(f"/api/v1/reviews/{review.id}", json={
        "rating": 5,
        "comment": "Updated comment"
    }, headers=headers)

    assert response.status_code == 200
    data = response.json()
    assert data["rating"] == 5
    assert data["comment"] == "Updated comment"


def test_delete_review(client: TestClient, user_token, test_service, db):
    from app.models import Booking, Review
    from app.models.booking import BookingStatus

    headers = {"Authorization": f"Bearer {user_token}"}

    # Create completed booking and review
    booking = Booking(
        user_id=1,
        service_id=test_service.id,
        start_time=datetime.utcnow() - timedelta(days=1),
        end_time=datetime.utcnow() - timedelta(hours=23),
        status=BookingStatus.COMPLETED
    )
    db.add(booking)
    db.commit()

    review = Review(
        booking_id=booking.id,
        user_id=1,
        service_id=test_service.id,
        rating=3,
        comment="To be deleted"
    )
    db.add(review)
    db.commit()

    # Delete review
    response = client.delete(f"/api/v1/reviews/{review.id}", headers=headers)
    assert response.status_code == 204


def test_get_service_reviews(client: TestClient, test_service, db):
    from app.models import Booking, Review
    from app.models.booking import BookingStatus

    # Create some reviews
    booking = Booking(
        user_id=1,
        service_id=test_service.id,
        start_time=datetime.utcnow() - timedelta(days=1),
        end_time=datetime.utcnow() - timedelta(hours=23),
        status=BookingStatus.COMPLETED
    )
    db.add(booking)
    db.commit()

    review = Review(
        booking_id=booking.id,
        user_id=1,
        service_id=test_service.id,
        rating=4,
        comment="Good service"
    )
    db.add(review)
    db.commit()

    response = client.get(f"/api/v1/services/{test_service.id}/reviews")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["rating"] == 4