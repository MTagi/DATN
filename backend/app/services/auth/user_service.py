"""
User Service
Business logic and data access layer for User
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models import User


class UserService:
    """Service for User business logic and data access"""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: str | int) -> Optional[User]:
        """Get User by ID"""
        return self.session.get(User, id)

    def get_all(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Get all Users with pagination"""
        stmt = select(User).offset(skip).limit(limit)
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def create(self, data: Dict[str, Any]) -> User:
        """Create new User"""
        entity = User(**data)
        self.session.add(entity)
        self.session.flush()
        return entity

    def update(self, id: str | int, data: Dict[str, Any]) -> Optional[User]:
        """Update User"""
        entity = self.get_by_id(id)
        if entity:
            for key, value in data.items():
                if hasattr(entity, key):
                    setattr(entity, key, value)
            self.session.flush()
        return entity

    def delete(self, id: str | int) -> bool:
        """Delete User"""
        entity = self.get_by_id(id)
        if entity:
            self.session.delete(entity)
            self.session.flush()
            return True
        return False

    def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        stmt = select(User).where(User.email == email)
        result = self.session.execute(stmt)
        return result.scalar_one_or_none()
