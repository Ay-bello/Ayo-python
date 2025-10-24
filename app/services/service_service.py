from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional
from decimal import Decimal
from app.models import Service
from app.schemas import ServiceCreate, ServiceUpdate


class ServiceService:
    @staticmethod
    def get_services(
        db: Session,
        q: Optional[str] = None,
        price_min: Optional[Decimal] = None,
        price_max: Optional[Decimal] = None,
        active: Optional[bool] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Service]:
        query = db.query(Service)

        filters = []
        if q:
            filters.append(or_(
                Service.title.ilike(f"%{q}%"),
                Service.description.ilike(f"%{q}%")
            ))
        if price_min is not None:
            filters.append(Service.price >= price_min)
        if price_max is not None:
            filters.append(Service.price <= price_max)
        if active is not None:
            filters.append(Service.is_active == active)

        if filters:
            query = query.filter(and_(*filters))

        return query.offset(skip).limit(limit).all()

    @staticmethod
    def get_service_by_id(db: Session, service_id: int) -> Service:
        return db.query(Service).filter(Service.id == service_id).first()

    @staticmethod
    def create_service(db: Session, service: ServiceCreate) -> Service:
        db_service = Service(**service.dict())
        db.add(db_service)
        db.commit()
        db.refresh(db_service)
        return db_service

    @staticmethod
    def update_service(db: Session, service_id: int, service_update: ServiceUpdate) -> Service:
        db_service = db.query(Service).filter(Service.id == service_id).first()
        if not db_service:
            return None

        update_data = service_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_service, field, value)

        db.commit()
        db.refresh(db_service)
        return db_service

    @staticmethod
    def delete_service(db: Session, service_id: int) -> bool:
        db_service = db.query(Service).filter(Service.id == service_id).first()
        if not db_service:
            return False

        db.delete(db_service)
        db.commit()
        return True