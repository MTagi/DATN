"""
AuditLog Service
Business logic and data access layer for AuditLog
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models import AuditLog


class AuditLogService:
    """Service for AuditLog business logic and data access"""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: str | int) -> Optional[AuditLog]:
        """Get AuditLog by ID"""
        return self.session.get(AuditLog, id)

    def get_all(self, skip: int = 0, limit: int = 100) -> List[AuditLog]:
        """Get all AuditLogs with pagination"""
        stmt = select(AuditLog).offset(skip).limit(limit)
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def create(self, data: Dict[str, Any]) -> AuditLog:
        """Create new AuditLog"""
        entity = AuditLog(**data)
        self.session.add(entity)
        self.session.flush()
        return entity

    def update(self, id: str | int, data: Dict[str, Any]) -> Optional[AuditLog]:
        """Update AuditLog"""
        entity = self.get_by_id(id)
        if entity:
            for key, value in data.items():
                if hasattr(entity, key):
                    setattr(entity, key, value)
            self.session.flush()
        return entity

    def delete(self, id: str | int) -> bool:
        """Delete AuditLog"""
        entity = self.get_by_id(id)
        if entity:
            self.session.delete(entity)
            self.session.flush()
            return True
        return False

    def count(self) -> int:
        """Count total AuditLogs"""
        stmt = select(AuditLog)
        result = self.session.execute(stmt)
        return len(list(result.scalars().all()))

    def exists(self, id: str | int) -> bool:
        """Check if AuditLog exists"""
        return self.get_by_id(id) is not None
