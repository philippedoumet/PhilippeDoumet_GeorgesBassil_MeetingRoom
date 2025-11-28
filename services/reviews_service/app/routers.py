from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from . import models, schemas
from .deps import (
    get_db,
    get_current_user,
    require_admin_or_facility_manager,
    CurrentUser,
)


router = APIRouter()


@router.get("/health", tags=["health"])
def health_check():
    return {"status": "ok", "service": "reviews"}


# ---------- CRUD & query endpoints ----------


@router.post(
    "/reviews",
    response_model=schemas.ReviewRead,
    status_code=status.HTTP_201_CREATED,
    tags=["reviews"],
)
def create_review(
    review_in: schemas.ReviewCreate,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    # You *could* enforce "only if user booked this room" by checking bookings_service,
    # but for now we'll allow any authenticated user to review.
    review = models.Review(
        user_id=current_user.id,
        room_id=review_in.room_id,
        rating=review_in.rating,
        comment=review_in.comment,
        status=models.ReviewStatus.pending,
    )

    db.add(review)
    db.commit()
    db.refresh(review)
    return review


@router.get(
    "/reviews",
    response_model=List[schemas.ReviewRead],
    tags=["reviews"],
)
def list_reviews(
    room_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    """
    - Admin / facility_manager: see all reviews (optionally filtered by room)
    - Regular user: see only approved reviews (optionally filtered by room)
    """
    query = db.query(models.Review)

    if room_id is not None:
        query = query.filter(models.Review.room_id == room_id)

    if current_user.role in ("admin", "facility_manager"):
        reviews = query.all()
    else:
        reviews = query.filter(models.Review.status == models.ReviewStatus.approved).all()

    return reviews


@router.get(
    "/reviews/my",
    response_model=List[schemas.ReviewRead],
    tags=["reviews"],
)
def list_my_reviews(
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    """Current user's own reviews (any status)."""
    reviews = (
        db.query(models.Review)
        .filter(models.Review.user_id == current_user.id)
        .all()
    )
    return reviews


@router.get(
    "/reviews/room/{room_id}",
    response_model=List[schemas.ReviewRead],
    tags=["reviews"],
)
def list_room_reviews(
    room_id: int,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    """
    Reviews for a specific room:
    - regular users see only approved reviews
    - admin/facility_manager sees all
    """
    query = db.query(models.Review).filter(models.Review.room_id == room_id)

    if current_user.role in ("admin", "facility_manager"):
        reviews = query.all()
    else:
        reviews = query.filter(models.Review.status == models.ReviewStatus.approved).all()

    return reviews


@router.put(
    "/reviews/{review_id}",
    response_model=schemas.ReviewRead,
    tags=["reviews"],
)
def update_review(
    review_id: int,
    review_update: schemas.ReviewUpdate,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    review = db.get(models.Review, review_id)
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found",
        )

    # Who can change what:
    # - Owner can change rating/comment
    # - Admin/facility_manager can change anything including status
    is_owner = review.user_id == current_user.id
    is_admin = current_user.role in ("admin", "facility_manager")

    if not is_owner and not is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not allowed to modify this review",
        )

    if review_update.rating is not None:
        if not is_owner and not is_admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not allowed to change rating",
            )
        review.rating = review_update.rating

    if review_update.comment is not None:
        if not is_owner and not is_admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not allowed to change comment",
            )
        review.comment = review_update.comment

    if review_update.status is not None:
        if not is_admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admin/facility_manager can change review status",
            )
        review.status = review_update.status

    db.add(review)
    db.commit()
    db.refresh(review)
    return review


@router.delete(
    "/reviews/{review_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["reviews"],
)
def delete_review(
    review_id: int,
    db: Session = Depends(get_db),
    current_user: CurrentUser = Depends(get_current_user),
):
    review = db.get(models.Review, review_id)
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found",
        )

    is_owner = review.user_id == current_user.id
    is_admin = current_user.role in ("admin", "facility_manager")

    if not is_owner and not is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not allowed to delete this review",
        )

    db.delete(review)
    db.commit()
    return
