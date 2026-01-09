"""User Schemas"""
from pydantic import BaseModel, EmailStr, Field, computed_field
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    email: EmailStr
    name: str
    school: Optional[str] = None
    description: Optional[str] = None

class UserCreate(UserBase):
    password: str
    role: Optional[str] = None

class UserUpdate(BaseModel):
    name: Optional[str] = None
    school: Optional[str] = None
    description: Optional[str] = None
    avatar: Optional[str] = None

class UserResponse(UserBase):
    id: str
    role: Optional[str] = None
    rolesid: Optional[int] = None
    avatar_url: Optional[str] = None
    created_at: datetime

    @computed_field
    @property
    def avatar(self) -> Optional[str]:
        """Computed field for avatar (alias of avatar_url)"""
        return self.avatar_url

    class Config:
        from_attributes = True
