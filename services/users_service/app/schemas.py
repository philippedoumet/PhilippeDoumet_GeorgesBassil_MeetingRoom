from typing import Optional
from pydantic import BaseModel, EmailStr
from .models import UserRole


class UserBase(BaseModel):
    username: str
    email: EmailStr
    name: str
    role: UserRole = UserRole.regular


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    name: Optional[str] = None
    password: Optional[str] = None


class UserRead(UserBase):
    id: int

    class Config:
        orm_mode = True  # fine for now with your current stack


class UserLogin(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
