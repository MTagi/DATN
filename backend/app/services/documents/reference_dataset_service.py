"""
DocumentLibrary Service
Business logic and data access layer for DocumentLibrary
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import select
from app.models import DocumentLibrary


class DocumentLibraryService:
    """Service for DocumentLibrary business logic and data access"""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: str) -> Optional[DocumentLibrary]:
        """Get DocumentLibrary by ID"""
        return self.session.get(DocumentLibrary, id)

    def get_by_id_with_files(self, id: str) -> Optional[DocumentLibrary]:
        """Get DocumentLibrary by ID with files loaded"""
        stmt = (
            select(DocumentLibrary)
            .options(joinedload(DocumentLibrary.files))
            .where(DocumentLibrary.id == id)
        )
        result = self.session.execute(stmt)
        return result.unique().scalar_one_or_none()

    def get_by_teacher(self, teacher_id: str, skip: int = 0, limit: int = 100) -> List[DocumentLibrary]:
        """Get all libraries for a teacher"""
        stmt = (
            select(DocumentLibrary)
            .where(DocumentLibrary.teacher_id == teacher_id)
            .order_by(DocumentLibrary.updated_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def get_all(self, skip: int = 0, limit: int = 100) -> List[DocumentLibrary]:
        """Get all libraries with pagination"""
        stmt = select(DocumentLibrary).offset(skip).limit(limit)
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def create(self, data: Dict[str, Any]) -> DocumentLibrary:
        """Create new DocumentLibrary"""
        entity = DocumentLibrary(**data)
        self.session.add(entity)
        self.session.flush()
        return entity

    def update(self, id: str, data: Dict[str, Any]) -> Optional[DocumentLibrary]:
        """Update DocumentLibrary"""
        entity = self.get_by_id(id)
        if entity:
            for key, value in data.items():
                if hasattr(entity, key):
                    setattr(entity, key, value)
            self.session.flush()
        return entity

    def update_graph_status(self, id: str, status: str, error: Optional[str] = None) -> Optional[DocumentLibrary]:
        """Update graph processing status"""
        entity = self.get_by_id(id)
        if entity:
            entity.graph_status = status
            entity.graph_error = error
            self.session.flush()
        return entity

    def delete(self, id: str) -> bool:
        """Delete DocumentLibrary and all its files"""
        entity = self.get_by_id(id)
        if entity:
            self.session.delete(entity)
            self.session.flush()
            return True
        return False

    def count_by_teacher(self, teacher_id: str) -> int:
        """Count libraries for a teacher"""
        stmt = select(DocumentLibrary).where(DocumentLibrary.teacher_id == teacher_id)
        result = self.session.execute(stmt)
        return len(list(result.scalars().all()))

    def exists(self, id: str) -> bool:
        """Check if DocumentLibrary exists"""
        return self.get_by_id(id) is not None

    def is_owner(self, library_id: str, teacher_id: str) -> bool:
        """Check if teacher owns the library"""
        entity = self.get_by_id(library_id)
        return entity is not None and entity.teacher_id == teacher_id


# Backward compatibility alias
ReferenceDatasetService = DocumentLibraryService
