from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, validator
from .models import ReviewStatus


class ReviewBase(BaseModel):
    room_id: int
    rating: int = Field(..., ge=1, le=5, description="Rating from 1 to 5")
    comment: Optional[str] = None


class ReviewCreate(ReviewBase):
    # user_id comes from JWT, not from client.
    pass


class ReviewUpdate(BaseModel):
    rating: Optional[int] = Field(None, ge=1, le=5)
    comment: Optional[str] = None
    status: Optional[ReviewStatus] = None  # only admins should change this


class ReviewRead(BaseModel):
    id: int
    user_id: int
    room_id: int
    rating: int
    comment: Optional[str]
    status: ReviewStatus
    created_at: datetime

    class Config:
        orm_mode = True
