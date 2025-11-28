from typing import Optional

from pydantic import BaseModel
from .models import RoomStatus


class RoomBase(BaseModel):
    name: str
    location: str
    capacity: int
    equipment: Optional[str] = None
    status: RoomStatus = RoomStatus.available


class RoomCreate(RoomBase):
    # For now we allow setting initial status; you could also omit and default to available.
    pass


class RoomUpdate(BaseModel):
    location: Optional[str] = None
    capacity: Optional[int] = None
    equipment: Optional[str] = None
    status: Optional[RoomStatus] = None


class RoomRead(RoomBase):
    id: int

    class Config:
        orm_mode = True
