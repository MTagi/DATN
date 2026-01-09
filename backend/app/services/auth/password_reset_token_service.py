"""
PasswordResetToken Service
Business logic and data access layer for PasswordResetToken
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models import PasswordResetToken


class PasswordResetTokenService:
    """Service for PasswordResetToken business logic and data access"""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: str | int) -> Optional[PasswordResetToken]:
        """Get PasswordResetToken by ID"""
        return self.session.get(PasswordResetToken, id)

    def get_all(self, skip: int = 0, limit: int = 100) -> List[PasswordResetToken]:
        """Get all PasswordResetTokens with pagination"""
        stmt = select(PasswordResetToken).offset(skip).limit(limit)
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def create(self, data: Dict[str, Any]) -> PasswordResetToken:
        """Create new PasswordResetToken"""
        entity = PasswordResetToken(**data)
        self.session.add(entity)
        self.session.flush()
        return entity

    def update(self, id: str | int, data: Dict[str, Any]) -> Optional[PasswordResetToken]:
        """Update PasswordResetToken"""
        entity = self.get_by_id(id)
        if entity:
            for key, value in data.items():
                if hasattr(entity, key):
                    setattr(entity, key, value)
            self.session.flush()
        return entity

    def delete(self, id: str | int) -> bool:
        """Delete PasswordResetToken"""
        entity = self.get_by_id(id)
        if entity:
            self.session.delete(entity)
            self.session.flush()
            return True
        return False

    def count(self) -> int:
        """Count total PasswordResetTokens"""
        stmt = select(PasswordResetToken)
        result = self.session.execute(stmt)
        return len(list(result.scalars().all()))

    def exists(self, id: str | int) -> bool:
        """Check if PasswordResetToken exists"""
        return self.get_by_id(id) is not None

    def get_by_token(self, token: str) -> Optional[PasswordResetToken]:
        """Get PasswordResetToken by token string"""
        stmt = select(PasswordResetToken).where(PasswordResetToken.token == token)
        result = self.session.execute(stmt)
        return result.scalar_one_or_none()

    def get_valid_token(self, token: str) -> Optional[PasswordResetToken]:
        """
        Get valid (not expired, not used) PasswordResetToken
        Returns None if token is invalid/expired/used
        """
        from datetime import datetime
        token_obj = self.get_by_token(token)
        if not token_obj:
            return None
        if token_obj.used_at is not None:
            return None
        if token_obj.expires_at < datetime.utcnow():
            return None
        return token_obj

    def mark_as_used(self, token: str) -> bool:
        """Mark token as used"""
        from datetime import datetime
        token_obj = self.get_by_token(token)
        if token_obj:
            token_obj.used_at = datetime.utcnow()
            self.session.flush()
            return True
        return False
