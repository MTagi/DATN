"""
Subject Service
Business logic and data access layer for Subject
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models import Subject


class SubjectService:
    """Service for Subject business logic and data access"""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: str) -> Optional[Subject]:
        """Get Subject by ID (excludes soft-deleted)"""
        entity = self.session.get(Subject, id)
        if entity and not entity.is_deleted:
            return entity
        return None

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Subject]:
        """Get all Subjects with pagination (excludes soft-deleted)"""
        stmt = select(Subject).where(Subject.is_deleted == False).offset(skip).limit(limit)
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def create(self, data: Dict[str, Any]) -> Subject:
        """Create new Subject"""
        entity = Subject(**data)
        self.session.add(entity)
        self.session.flush()
        return entity

    def update(self, id: str, data: Dict[str, Any]) -> Optional[Subject]:
        """Update Subject"""
        entity = self.get_by_id(id)
        if entity:
            for key, value in data.items():
                if hasattr(entity, key):
                    setattr(entity, key, value)
            self.session.flush()
        return entity

    def delete(self, id: str) -> bool:
        """Soft delete Subject"""
        entity = self.session.get(Subject, id)
        if entity and not entity.is_deleted:
            entity.is_deleted = True
            self.session.flush()
            return True
        return False

    def count(self) -> int:
        """Count total Subjects (excludes soft-deleted)"""
        stmt = select(Subject).where(Subject.is_deleted == False)
        result = self.session.execute(stmt)
        return len(list(result.scalars().all()))

    def exists(self, id: str) -> bool:
        """Check if Subject exists"""
        return self.get_by_id(id) is not None
