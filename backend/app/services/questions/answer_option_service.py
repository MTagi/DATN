"""
AnswerOption Service
Business logic and data access layer for AnswerOption
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models import AnswerOption


class AnswerOptionService:
    """Service for AnswerOption business logic and data access"""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: str) -> Optional[AnswerOption]:
        """Get AnswerOption by ID"""
        return self.session.get(AnswerOption, id)

    def get_all(self, skip: int = 0, limit: int = 100) -> List[AnswerOption]:
        """Get all AnswerOptions with pagination"""
        stmt = select(AnswerOption).offset(skip).limit(limit)
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def create(self, data: Dict[str, Any]) -> AnswerOption:
        """Create new AnswerOption"""
        entity = AnswerOption(**data)
        self.session.add(entity)
        self.session.flush()
        return entity

    def update(self, id: str, data: Dict[str, Any]) -> Optional[AnswerOption]:
        """Update AnswerOption"""
        entity = self.get_by_id(id)
        if entity:
            for key, value in data.items():
                if hasattr(entity, key):
                    setattr(entity, key, value)
            self.session.flush()
        return entity

    def delete(self, id: str) -> bool:
        """Delete AnswerOption"""
        entity = self.get_by_id(id)
        if entity:
            self.session.delete(entity)
            self.session.flush()
            return True
        return False

    def count(self) -> int:
        """Count total AnswerOptions"""
        stmt = select(AnswerOption)
        result = self.session.execute(stmt)
        return len(list(result.scalars().all()))

    def exists(self, id: str) -> bool:
        """Check if AnswerOption exists"""
        return self.get_by_id(id) is not None
