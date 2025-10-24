from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional
from datetime import datetime
from app.models import Booking, Service, User
from app.models.booking import BookingStatus
from app.models.user import UserRole
from app.schemas import BookingCreate, BookingUpdate


class BookingService:
    @staticmethod
    def check_booking_conflict(
        db: Session,
        service_id: int,
        start_time: datetime,
        end_time: datetime,
        exclude_booking_id: Optional[int] = None
    ) -> bool:
        query = db.query(Booking).filter(
            and_(
                Booking.service_id == service_id,
                Booking.status.in_([BookingStatus.CONFIRMED, BookingStatus.PENDING]),
                or_(
                    and_(Booking.start_time <= start_time, Booking.end_time > start_time),
                    and_(Booking.start_time < end_time, Booking.end_time >= end_time),
                    and_(Booking.start_time >= start_time, Booking.end_time <= end_time)
                )
            )
        )

        if exclude_booking_id:
            query = query.filter(Booking.id != exclude_booking_id)

        return query.first() is not None

    @staticmethod
    def get_bookings(
        db: Session,
        user: User,
        status: Optional[BookingStatus] = None,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Booking]:
        query = db.query(Booking)

        if user.role == UserRole.USER:
            query = query.filter(Booking.user_id == user.id)

        filters = []
        if status:
            filters.append(Booking.status == status)
        if date_from:
            filters.append(Booking.start_time >= date_from)
        if date_to:
            filters.append(Booking.end_time <= date_to)

        if filters:
            query = query.filter(and_(*filters))

        return query.offset(skip).limit(limit).all()

    @staticmethod
    def get_booking_by_id(db: Session, booking_id: int, user: User) -> Booking:
        query = db.query(Booking).filter(Booking.id == booking_id)

        if user.role == UserRole.USER:
            query = query.filter(Booking.user_id == user.id)

        return query.first()

    @staticmethod
    def create_booking(db: Session, booking: BookingCreate, user_id: int) -> Booking:
        service = db.query(Service).filter(Service.id == booking.service_id).first()
        if not service or not service.is_active:
            return None

        if BookingService.check_booking_conflict(
            db, booking.service_id, booking.start_time, booking.end_time
        ):
            return None

        db_booking = Booking(
            user_id=user_id,
            service_id=booking.service_id,
            start_time=booking.start_time,
            end_time=booking.end_time
        )
        db.add(db_booking)
        db.commit()
        db.refresh(db_booking)
        return db_booking

    @staticmethod
    def update_booking(
        db: Session,
        booking_id: int,
        booking_update: BookingUpdate,
        user: User
    ) -> Booking:
        db_booking = BookingService.get_booking_by_id(db, booking_id, user)
        if not db_booking:
            return None

        update_data = booking_update.dict(exclude_unset=True)

        if 'start_time' in update_data or 'end_time' in update_data:
            start_time = update_data.get('start_time', db_booking.start_time)
            end_time = update_data.get('end_time', db_booking.end_time)

            if user.role == UserRole.USER and db_booking.status not in [
                BookingStatus.PENDING, BookingStatus.CONFIRMED
            ]:
                return None

            if BookingService.check_booking_conflict(
                db, db_booking.service_id, start_time, end_time, booking_id
            ):
                return None

        if user.role == UserRole.USER and 'status' in update_data:
            if update_data['status'] not in [BookingStatus.CANCELLED]:
                return None

        for field, value in update_data.items():
            setattr(db_booking, field, value)

        db.commit()
        db.refresh(db_booking)
        return db_booking

    @staticmethod
    def delete_booking(db: Session, booking_id: int, user: User) -> bool:
        db_booking = BookingService.get_booking_by_id(db, booking_id, user)
        if not db_booking:
            return False

        if user.role == UserRole.USER:
            if db_booking.start_time <= datetime.utcnow():
                return False

        db.delete(db_booking)
        db.commit()
        return True