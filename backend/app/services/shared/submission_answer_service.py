"""
SubmissionAnswer Service
Business logic and data access layer for SubmissionAnswer
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models import SubmissionAnswer


class SubmissionAnswerService:
    """Service for SubmissionAnswer business logic and data access"""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: str | int) -> Optional[SubmissionAnswer]:
        """Get SubmissionAnswer by ID"""
        return self.session.get(SubmissionAnswer, id)

    def get_all(self, skip: int = 0, limit: int = 100) -> List[SubmissionAnswer]:
        """Get all SubmissionAnswers with pagination"""
        stmt = select(SubmissionAnswer).offset(skip).limit(limit)
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def create(self, data: Dict[str, Any]) -> SubmissionAnswer:
        """Create new SubmissionAnswer"""
        entity = SubmissionAnswer(**data)
        self.session.add(entity)
        self.session.flush()
        return entity

    def update(self, id: str | int, data: Dict[str, Any]) -> Optional[SubmissionAnswer]:
        """Update SubmissionAnswer"""
        entity = self.get_by_id(id)
        if entity:
            for key, value in data.items():
                if hasattr(entity, key):
                    setattr(entity, key, value)
            self.session.flush()
        return entity

    def delete(self, id: str | int) -> bool:
        """Delete SubmissionAnswer"""
        entity = self.get_by_id(id)
        if entity:
            self.session.delete(entity)
            self.session.flush()
            return True
        return False

    def count(self) -> int:
        """Count total SubmissionAnswers"""
        stmt = select(SubmissionAnswer)
        result = self.session.execute(stmt)
        return len(list(result.scalars().all()))

    def exists(self, id: str | int) -> bool:
        """Check if SubmissionAnswer exists"""
        return self.get_by_id(id) is not None
