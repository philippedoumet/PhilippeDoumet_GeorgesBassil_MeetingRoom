from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from . import models, schemas
from .deps import get_db, get_current_user, require_admin_or_facility_manager, CurrentUser


router = APIRouter()


@router.get("/health", tags=["health"])
def health_check():
    return {"status": "ok", "service": "bookings"}


# --------- helper for overlap check ---------


def _has_conflict(
    db: Session,
    room_id: int,
    start_time: datetime,
    end_time: datetime,
    exclude_booking_id: Optional[int] = None,
) -> bool:
    """
    Returns True if there is an overlapping active booking for this room.
    Overlap: [start, end) intersects with existing [b.start, b.end)
    """
    if start_time >= end_time:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="start_time must be before end_time",
        )

    query = (
        db.query(models.Booking)
        .filter(
            models.Booking.room_id == room_id,
            models.Booking.status == models.BookingStatus.active,
            models.Booking.start_time < end_time,
            models.Booking.end_time > start_time,
        )
    )

    if exclude_booking_id is not None:
        query = query.filter(models.Booking.id != exclude_booking_id)

    return db.query(query.exists()).scalar()


# --------- CRUD endpoints ---------


@router.get(
    "/bookings",
    response_model=List[schemas.BookingRead],
    tags=["bookings"],
)
def list_bookings(
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    """
    - Admin / facility_manager: see all bookings
    - Regular user: see only own bookings
    """
    if current_user.role in ("admin", "facility_manager"):
        bookings = db.query(models.Booking).all()
    else:
        bookings = (
            db.query(models.Booking)
            .filter(models.Booking.user_id == current_user.id)
            .all()
        )
    return bookings


@router.get(
    "/bookings/my",
    response_model=List[schemas.BookingRead],
    tags=["bookings"],
)
def list_my_bookings(
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    """Current user's booking history."""
    bookings = (
        db.query(models.Booking)
        .filter(models.Booking.user_id == current_user.id)
        .all()
    )
    return bookings


@router.post(
    "/bookings",
    response_model=schemas.BookingRead,
    status_code=status.HTTP_201_CREATED,
    tags=["bookings"],
)
def create_booking(
    booking_in: schemas.BookingCreate,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    # Check for conflicts
    if _has_conflict(
        db,
        room_id=booking_in.room_id,
        start_time=booking_in.start_time,
        end_time=booking_in.end_time,
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Room is already booked for this time range",
        )

    booking = models.Booking(
        user_id=current_user.id,
        room_id=booking_in.room_id,
        start_time=booking_in.start_time,
        end_time=booking_in.end_time,
        status=models.BookingStatus.active,
    )

    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


@router.put(
    "/bookings/{booking_id}",
    response_model=schemas.BookingRead,
    tags=["bookings"],
)
def update_booking(
    booking_id: int,
    booking_update: schemas.BookingUpdate,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    booking = db.get(models.Booking, booking_id)
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found",
        )

    # Only owner or admin/facility_manager can modify
    if (
        booking.user_id != current_user.id
        and current_user.role not in ("admin", "facility_manager")
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not allowed to modify this booking",
        )

    # Apply changes
    new_room_id = booking_update.room_id or booking.room_id
    new_start = booking_update.start_time or booking.start_time
    new_end = booking_update.end_time or booking.end_time

    # If any timing/room change, re-check availability
    if (
        booking_update.room_id is not None
        or booking_update.start_time is not None
        or booking_update.end_time is not None
    ):
        if _has_conflict(
            db,
            room_id=new_room_id,
            start_time=new_start,
            end_time=new_end,
            exclude_booking_id=booking.id,
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Room is already booked for this updated time range",
            )

    booking.room_id = new_room_id
    booking.start_time = new_start
    booking.end_time = new_end

    if booking_update.status is not None:
        booking.status = booking_update.status

    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


@router.delete(
    "/bookings/{booking_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["bookings"],
)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    booking = db.get(models.Booking, booking_id)
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found",
        )

    # Only owner or admin/facility_manager can cancel
    if (
        booking.user_id != current_user.id
        and current_user.role not in ("admin", "facility_manager")
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not allowed to cancel this booking",
        )

    booking.status = models.BookingStatus.cancelled
    db.add(booking)
    db.commit()
    return


# --------- Availability check ---------


@router.get(
    "/bookings/availability",
    response_model=schemas.AvailabilityResponse,
    tags=["bookings"],
)
def check_availability(
    room_id: int = Query(...),
    start_time: datetime = Query(...),
    end_time: datetime = Query(...),
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    conflict = _has_conflict(
        db,
        room_id=room_id,
        start_time=start_time,
        end_time=end_time,
    )
    return schemas.AvailabilityResponse(
        room_id=room_id,
        start_time=start_time,
        end_time=end_time,
        available=not conflict,
    )
