"""
Topic Service
Business logic and data access layer for Topic
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models import Topic


class TopicService:
    """Service for Topic business logic and data access"""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: str) -> Optional[Topic]:
        """Get Topic by ID (excludes soft-deleted)"""
        entity = self.session.get(Topic, id)
        if entity and not entity.is_deleted:
            return entity
        return None

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Topic]:
        """Get all Topics with pagination (excludes soft-deleted)"""
        stmt = select(Topic).where(Topic.is_deleted == False).offset(skip).limit(limit)
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def create(self, data: Dict[str, Any]) -> Topic:
        """Create new Topic"""
        entity = Topic(**data)
        self.session.add(entity)
        self.session.flush()
        return entity

    def update(self, id: str, data: Dict[str, Any]) -> Optional[Topic]:
        """Update Topic"""
        entity = self.get_by_id(id)
        if entity:
            for key, value in data.items():
                if hasattr(entity, key):
                    setattr(entity, key, value)
            self.session.flush()
        return entity

    def delete(self, id: str) -> bool:
        """Soft delete Topic"""
        entity = self.session.get(Topic, id)
        if entity and not entity.is_deleted:
            entity.is_deleted = True
            self.session.flush()
            return True
        return False

    def count(self) -> int:
        """Count total Topics (excludes soft-deleted)"""
        stmt = select(Topic).where(Topic.is_deleted == False)
        result = self.session.execute(stmt)
        return len(list(result.scalars().all()))

    def exists(self, id: str) -> bool:
        """Check if Topic exists"""
        return self.get_by_id(id) is not None
