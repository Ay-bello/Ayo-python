from pydantic import BaseModel
from datetime import datetime
from typing import Optional
from decimal import Decimal


class ServiceBase(BaseModel):
    title: str
    description: Optional[str] = None
    price: Decimal
    duration_minutes: int


class ServiceCreate(ServiceBase):
    pass


class ServiceUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    price: Optional[Decimal] = None
    duration_minutes: Optional[int] = None
    is_active: Optional[bool] = None


class ServiceResponse(ServiceBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True