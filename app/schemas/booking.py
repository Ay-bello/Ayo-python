from pydantic import BaseModel, validator
from datetime import datetime
from app.models.booking import BookingStatus
from typing import Optional


class BookingBase(BaseModel):
    service_id: int
    start_time: datetime
    end_time: datetime

    @validator('end_time')
    def end_time_must_be_after_start_time(cls, v, values, **kwargs):
        if 'start_time' in values and v <= values['start_time']:
            raise ValueError('end_time must be after start_time')
        return v


class BookingCreate(BookingBase):
    pass


class BookingUpdate(BaseModel):
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    status: Optional[BookingStatus] = None

    @validator('end_time')
    def end_time_must_be_after_start_time(cls, v, values, **kwargs):
        if 'start_time' in values and v and v <= values['start_time']:
            raise ValueError('end_time must be after start_time')
        return v


class BookingResponse(BookingBase):
    id: int
    user_id: int
    status: BookingStatus
    created_at: datetime

    class Config:
        from_attributes = True