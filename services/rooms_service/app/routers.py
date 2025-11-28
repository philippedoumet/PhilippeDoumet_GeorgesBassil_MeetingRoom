from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from . import models, schemas
from .deps import (
    get_db,
    get_current_user,
    require_admin_or_facility_manager,
)

router = APIRouter()


@router.get("/health", tags=["health"])
def health_check():
    return {"status": "ok", "service": "rooms"}


# ---------- CRUD endpoints ----------

@router.post(
    "/rooms",
    response_model=schemas.RoomRead,
    status_code=status.HTTP_201_CREATED,
    tags=["rooms"],
    dependencies=[Depends(require_admin_or_facility_manager)],
)
def create_room(
    room_in: schemas.RoomCreate,
    db: Session = Depends(get_db),
):
    # Ensure unique room name
    existing = (
        db.query(models.Room)
        .filter(models.Room.name == room_in.name)
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Room with this name already exists",
        )

    room = models.Room(
        name=room_in.name,
        location=room_in.location,
        capacity=room_in.capacity,
        equipment=room_in.equipment,
        status=room_in.status,
    )

    db.add(room)
    db.commit()
    db.refresh(room)
    return room


@router.get(
    "/rooms",
    response_model=List[schemas.RoomRead],
    tags=["rooms"],
)
def list_rooms(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),  # any authenticated user can view
):
    rooms = db.query(models.Room).all()
    return rooms


@router.get(
    "/rooms/{room_id}",
    response_model=schemas.RoomRead,
    tags=["rooms"],
)
def get_room(
    room_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    room = db.get(models.Room, room_id)
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found",
        )
    return room


@router.put(
    "/rooms/{room_id}",
    response_model=schemas.RoomRead,
    tags=["rooms"],
    dependencies=[Depends(require_admin_or_facility_manager)],
)
def update_room(
    room_id: int,
    room_update: schemas.RoomUpdate,
    db: Session = Depends(get_db),
):
    room = db.get(models.Room, room_id)
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found",
        )

    if room_update.location is not None:
        room.location = room_update.location

    if room_update.capacity is not None:
        room.capacity = room_update.capacity

    if room_update.equipment is not None:
        room.equipment = room_update.equipment

    if room_update.status is not None:
        room.status = room_update.status

    db.add(room)
    db.commit()
    db.refresh(room)
    return room


@router.delete(
    "/rooms/{room_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["rooms"],
    dependencies=[Depends(require_admin_or_facility_manager)],
)
def delete_room(
    room_id: int,
    db: Session = Depends(get_db),
):
    room = db.get(models.Room, room_id)
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Room not found",
        )

    db.delete(room)
    db.commit()
    return


# ---------- Availability search ----------

@router.get(
    "/rooms/available",
    response_model=List[schemas.RoomRead],
    tags=["rooms"],
)
def get_available_rooms(
    min_capacity: Optional[int] = None,
    location: Optional[str] = None,
    equipment: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Retrieve available rooms filtered by:
    - min_capacity: only rooms with capacity >= this number
    - location: substring match in location
    - equipment: substring match in equipment string
    """
    query = db.query(models.Room).filter(models.Room.status == models.RoomStatus.available)

    if min_capacity is not None:
        query = query.filter(models.Room.capacity >= min_capacity)

    if location:
        query = query.filter(models.Room.location.ilike(f"%{location}%"))

    if equipment:
        query = query.filter(models.Room.equipment.ilike(f"%{equipment}%"))

    rooms = query.all()
    return rooms
