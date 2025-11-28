from sqlalchemy import Column, Integer, String, Enum
import enum

from common.db.base import Base


class RoomStatus(str, enum.Enum):
    available = "available"
    booked = "booked"
    out_of_service = "out_of_service"


class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True, nullable=False)
    location = Column(String(255), nullable=False)
    capacity = Column(Integer, nullable=False)
    # e.g. "projector,whiteboard,video-conference"
    equipment = Column(String(255), nullable=True)
    status = Column(
        Enum(RoomStatus),
        nullable=False,
        default=RoomStatus.available,
    )
