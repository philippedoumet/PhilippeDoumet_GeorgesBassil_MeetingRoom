from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from . import schemas, models
from .deps import get_db, get_current_user
from common.auth.security import hash_password, verify_password
from common.auth.jwt_utils import create_access_token
from typing import List


router = APIRouter()


@router.get("/health", tags=["health"])
def health_check():
    return {"status": "ok", "service": "users"}


@router.post("/users/register", response_model=schemas.UserRead, tags=["users"])
def register_user(
    user_in: schemas.UserCreate,
    db: Session = Depends(get_db),
):
    # Check if username or email already exists
    existing = (
        db.query(models.User)
        .filter(
            or_(
                models.User.username == user_in.username,
                models.User.email == user_in.email,
            )
        )
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already registered",
        )

    user = models.User(
        username=user_in.username,
        email=user_in.email,
        name=user_in.name,
        role=user_in.role,
        password_hash=hash_password(user_in.password),
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


@router.post("/users/login", response_model=schemas.Token, tags=["auth"])
def login(
    credentials: schemas.UserLogin,
    db: Session = Depends(get_db),
):
    user = (
        db.query(models.User)
        .filter(models.User.username == credentials.username)
        .first()
    )

    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    token_data = {
        "sub": str(user.id),
        "role": user.role.value if hasattr(user.role, "value") else str(user.role),
    }
    access_token = create_access_token(token_data)

    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/users/me", response_model=schemas.UserRead, tags=["users"])
def read_current_user(current_user: models.User = Depends(get_current_user)):
    return current_user


# ---------- NEW ENDPOINTS BELOW ----------

@router.get("/users", response_model=list[schemas.UserRead], tags=["users"])
def list_users(
    db: Session = Depends(get_db),
):
    """Get all users (later we can restrict to admin)."""
    users = db.query(models.User).all()
    return users


@router.get("/users/{username}", response_model=schemas.UserRead, tags=["users"])
def get_user_by_username(
    username: str,
    db: Session = Depends(get_db),
):
    """Get a specific user by username."""
    user = (
        db.query(models.User)
        .filter(models.User.username == username)
        .first()
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return user


@router.put("/users/me", response_model=schemas.UserRead, tags=["users"])
def update_current_user(
    user_update: schemas.UserUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """Update the current user's profile (email/name/password)."""

    # If email is changing, ensure it's not already taken
    if user_update.email and user_update.email != current_user.email:
        email_exists = (
            db.query(models.User)
            .filter(models.User.email == user_update.email)
            .first()
        )
        if email_exists:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already in use",
            )

        current_user.email = user_update.email

    if user_update.name:
        current_user.name = user_update.name

    if user_update.password:
        current_user.password_hash = hash_password(user_update.password)

    db.add(current_user)
    db.commit()
    db.refresh(current_user)

    return current_user


@router.delete("/users/me", status_code=status.HTTP_204_NO_CONTENT, tags=["users"])
def delete_current_user(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """Delete the current user's account."""
    db.delete(current_user)
    db.commit()
    return
