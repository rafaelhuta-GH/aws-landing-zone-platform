"""User schemas"""

from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


class UserCreate(BaseModel):
    """User creation schema"""

    username: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    """User login schema"""

    username: str
    password: str


class UserResponse(BaseModel):
    """User response schema"""

    username: str
    email: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True
