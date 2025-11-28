from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from . import schemas, models
from .deps import get_db, get_current_user
from common.auth.security import hash_password, verify_password
from common.auth.jwt_utils import create_access_token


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
