from sqlalchemy.orm import Session
from typing import List
from app.models import Review, Booking, User
from app.models.booking import BookingStatus
from app.models.user import UserRole
from app.schemas import ReviewCreate, ReviewUpdate


class ReviewService:
    @staticmethod
    def can_create_review(db: Session, booking_id: int, user_id: int) -> bool:
        booking = db.query(Booking).filter(
            Booking.id == booking_id,
            Booking.user_id == user_id,
            Booking.status == BookingStatus.COMPLETED
        ).first()

        if not booking:
            return False

        existing_review = db.query(Review).filter(Review.booking_id == booking_id).first()
        return existing_review is None

    @staticmethod
    def create_review(db: Session, review: ReviewCreate, user_id: int) -> Review:
        if not ReviewService.can_create_review(db, review.booking_id, user_id):
            return None

        booking = db.query(Booking).filter(Booking.id == review.booking_id).first()

        db_review = Review(
            booking_id=review.booking_id,
            user_id=user_id,
            service_id=booking.service_id,
            rating=review.rating,
            comment=review.comment
        )
        db.add(db_review)
        db.commit()
        db.refresh(db_review)
        return db_review

    @staticmethod
    def get_reviews_for_service(
        db: Session,
        service_id: int,
        skip: int = 0,
        limit: int = 100
    ) -> List[Review]:
        return db.query(Review).filter(
            Review.service_id == service_id
        ).offset(skip).limit(limit).all()

    @staticmethod
    def get_review_by_id(db: Session, review_id: int) -> Review:
        return db.query(Review).filter(Review.id == review_id).first()

    @staticmethod
    def update_review(
        db: Session,
        review_id: int,
        review_update: ReviewUpdate,
        user: User
    ) -> Review:
        db_review = db.query(Review).filter(Review.id == review_id).first()
        if not db_review:
            return None

        if user.role == UserRole.USER and db_review.user_id != user.id:
            return None

        update_data = review_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_review, field, value)

        db.commit()
        db.refresh(db_review)
        return db_review

    @staticmethod
    def delete_review(db: Session, review_id: int, user: User) -> bool:
        db_review = db.query(Review).filter(Review.id == review_id).first()
        if not db_review:
            return False

        if user.role == UserRole.USER and db_review.user_id != user.id:
            return False

        db.delete(db_review)
        db.commit()
        return True