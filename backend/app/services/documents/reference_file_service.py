"""
DocumentFile Service
Business logic and data access layer for DocumentFile
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models import DocumentFile


class DocumentFileService:
    """Service for DocumentFile business logic and data access"""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: str) -> Optional[DocumentFile]:
        """Get DocumentFile by ID"""
        return self.session.get(DocumentFile, id)

    def get_by_library(self, library_id: str, skip: int = 0, limit: int = 100) -> List[DocumentFile]:
        """Get all files for a library"""
        stmt = (
            select(DocumentFile)
            .where(DocumentFile.library_id == library_id)
            .order_by(DocumentFile.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def get_all(self, skip: int = 0, limit: int = 100) -> List[DocumentFile]:
        """Get all files with pagination"""
        stmt = select(DocumentFile).offset(skip).limit(limit)
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def create(self, data: Dict[str, Any]) -> DocumentFile:
        """Create new DocumentFile"""
        entity = DocumentFile(**data)
        self.session.add(entity)
        self.session.flush()
        return entity

    def update(self, id: str, data: Dict[str, Any]) -> Optional[DocumentFile]:
        """Update DocumentFile"""
        entity = self.get_by_id(id)
        if entity:
            for key, value in data.items():
                if hasattr(entity, key):
                    setattr(entity, key, value)
            self.session.flush()
        return entity

    def update_processing_status(self, id: str, status: str, error: Optional[str] = None) -> Optional[DocumentFile]:
        """Update file processing status"""
        entity = self.get_by_id(id)
        if entity:
            entity.processing_status = status
            entity.processing_error = error
            self.session.flush()
        return entity

    def delete(self, id: str) -> bool:
        """Delete DocumentFile"""
        entity = self.get_by_id(id)
        if entity:
            self.session.delete(entity)
            self.session.flush()
            return True
        return False

    def count_by_library(self, library_id: str) -> int:
        """Count files in a library"""
        stmt = select(DocumentFile).where(DocumentFile.library_id == library_id)
        result = self.session.execute(stmt)
        return len(list(result.scalars().all()))

    def exists(self, id: str) -> bool:
        """Check if DocumentFile exists"""
        return self.get_by_id(id) is not None

    def get_pending_files(self, limit: int = 10) -> List[DocumentFile]:
        """Get files pending processing"""
        stmt = (
            select(DocumentFile)
            .where(DocumentFile.processing_status == "pending")
            .order_by(DocumentFile.created_at.asc())
            .limit(limit)
        )
        result = self.session.execute(stmt)
        return list(result.scalars().all())


# Backward compatibility alias
ReferenceFileService = DocumentFileService
