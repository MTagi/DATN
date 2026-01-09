"""
Grade Service
Business logic and data access layer for Grade
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models import Grade


class GradeService:
    """Service for Grade business logic and data access"""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: str) -> Optional[Grade]:
        """Get Grade by ID"""
        return self.session.get(Grade, id)

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Grade]:
        """Get all Grades with pagination"""
        stmt = select(Grade).offset(skip).limit(limit)
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def create(self, data: Dict[str, Any]) -> Grade:
        """Create new Grade"""
        entity = Grade(**data)
        self.session.add(entity)
        self.session.flush()
        return entity

    def update(self, id: str, data: Dict[str, Any]) -> Optional[Grade]:
        """Update Grade"""
        entity = self.get_by_id(id)
        if entity:
            for key, value in data.items():
                if hasattr(entity, key):
                    setattr(entity, key, value)
            self.session.flush()
        return entity

    def delete(self, id: str) -> bool:
        """Delete Grade"""
        entity = self.get_by_id(id)
        if entity:
            self.session.delete(entity)
            self.session.flush()
            return True
        return False

    def count(self) -> int:
        """Count total Grades"""
        stmt = select(Grade)
        result = self.session.execute(stmt)
        return len(list(result.scalars().all()))

    def exists(self, id: str) -> bool:
        """Check if Grade exists"""
        return self.get_by_id(id) is not None
