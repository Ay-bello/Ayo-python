from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from decimal import Decimal
from app.db.database import get_db
from app.core.deps import get_admin_user
from app.schemas import ServiceCreate, ServiceUpdate, ServiceResponse, ReviewResponse
from app.services.service_service import ServiceService
from app.services.review_service import ReviewService
from app.models import User

router = APIRouter()


@router.get("", response_model=List[ServiceResponse])
def get_services(
    q: Optional[str] = Query(None, description="Search query for title and description"),
    price_min: Optional[Decimal] = Query(None, description="Minimum price filter"),
    price_max: Optional[Decimal] = Query(None, description="Maximum price filter"),
    active: Optional[bool] = Query(None, description="Filter by active status"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    return ServiceService.get_services(db, q, price_min, price_max, active, skip, limit)


@router.get("/{service_id}", response_model=ServiceResponse)
def get_service(service_id: int, db: Session = Depends(get_db)):
    service = ServiceService.get_service_by_id(db, service_id)
    if not service:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service not found"
        )
    return service


@router.post("", response_model=ServiceResponse, status_code=status.HTTP_201_CREATED)
def create_service(
    service: ServiceCreate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_admin_user)
):
    return ServiceService.create_service(db, service)


@router.patch("/{service_id}", response_model=ServiceResponse)
def update_service(
    service_id: int,
    service_update: ServiceUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_admin_user)
):
    updated_service = ServiceService.update_service(db, service_id, service_update)
    if not updated_service:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service not found"
        )
    return updated_service


@router.delete("/{service_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_service(
    service_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_admin_user)
):
    success = ServiceService.delete_service(db, service_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service not found"
        )


@router.get("/{service_id}/reviews", response_model=List[ReviewResponse])
def get_service_reviews(
    service_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    service = ServiceService.get_service_by_id(db, service_id)
    if not service:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service not found"
        )
    return ReviewService.get_reviews_for_service(db, service_id, skip, limit)