from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field
from .models import BookingStatus


class BookingBase(BaseModel):
    room_id: int
    start_time: datetime = Field(..., description="ISO datetime with timezone if possible")
    end_time: datetime = Field(..., description="Must be after start_time")


class BookingCreate(BookingBase):
    # user_id comes from JWT (current_user), not from the client
    pass


class BookingUpdate(BaseModel):
    room_id: Optional[int] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    status: Optional[BookingStatus] = None


class BookingRead(BaseModel):
    id: int
    user_id: int
    room_id: int
    start_time: datetime
    end_time: datetime
    status: BookingStatus

    class Config:
        orm_mode = True


class AvailabilityResponse(BaseModel):
    room_id: int
    start_time: datetime
    end_time: datetime
    available: bool
