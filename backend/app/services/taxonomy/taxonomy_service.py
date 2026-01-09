"""
Taxonomy Service
Business logic and data access layer for Taxonomy (Subject, Grade, Topic)
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import select, or_
from app.models.taxonomy.taxonomy import Subject, Grade, Topic


class TaxonomyService:
    """Service for Taxonomy business logic and data access"""

    def __init__(self, session: Session):
        self.session = session

    def get_all_subjects(self, user_id: Optional[str] = None) -> List[Subject]:
        """Get all subjects"""
        stmt = select(Subject).where(Subject.is_deleted == False)
        if user_id:
            stmt = stmt.where(Subject.usersid == user_id)
        stmt = stmt.order_by(Subject.name)
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def get_all_grades(self, user_id: Optional[str] = None) -> List[Grade]:
        """Get all grades"""
        if user_id:
            stmt = select(Grade).where(or_(Grade.usersid == user_id, Grade.usersid.is_(None)))
        else:
            stmt = select(Grade)
        stmt = stmt.order_by(Grade.id)
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def get_grade_by_id(self, grade_id: str) -> Optional[Grade]:
        """Get grade by id"""
        return self.session.get(Grade, grade_id)

    def create_grade(self, data: Dict[str, Any]) -> Grade:
        """Create new grade"""
        entity = Grade(**data)
        self.session.add(entity)
        self.session.flush()
        return entity

    def update_grade(self, grade_id: str, data: Dict[str, Any], user_id: Optional[str] = None) -> Optional[Grade]:
        """Update grade"""
        entity = self.session.get(Grade, grade_id)
        if entity:
            if user_id and entity.usersid != user_id:
                return None
            for key, value in data.items():
                if hasattr(entity, key):
                    setattr(entity, key, value)
            self.session.flush()
            return entity
        return None

    def delete_grade(self, grade_id: str, user_id: Optional[str] = None) -> bool:
        """Delete grade"""
        entity = self.session.get(Grade, grade_id)
        if entity:
            if user_id and entity.usersid != user_id:
                return False
            self.session.delete(entity)
            self.session.flush()
            return True
        return False

    def grade_has_topics(self, grade_id: str) -> bool:
        """Check if grade has any active topics"""
        stmt = select(Topic.id).where(Topic.grade_id == grade_id, Topic.is_deleted == False).limit(1)
        result = self.session.execute(stmt).first()
        return result is not None

    def get_all_topics(self, subject_id: Optional[str] = None, user_id: Optional[str] = None) -> List[Topic]:
        """Get all topics, optionally filtered by subject"""
        stmt = (
            select(Topic)
            .join(Subject, Topic.subject_id == Subject.id)
            .where(Topic.is_deleted == False)
            .where(Subject.is_deleted == False)
        )
        if user_id:
            stmt = stmt.where(Subject.usersid == user_id)
        if subject_id:
            stmt = stmt.where(Topic.subject_id == subject_id)
        stmt = stmt.order_by(Topic.name)
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def get_subject_by_id(self, subject_id: str) -> Optional[Subject]:
        """Get subject by id (excluding soft-deleted)"""
        subject = self.session.get(Subject, subject_id)
        if subject and not subject.is_deleted:
            return subject
        return None

    def get_topic_by_id(self, topic_id: str) -> Optional[Topic]:
        """Get topic by id (excluding soft-deleted)"""
        topic = self.session.get(Topic, topic_id)
        if topic and not topic.is_deleted:
            return topic
        return None

    def create_subject(self, data: Dict[str, Any]) -> Subject:
        """Create new subject"""
        entity = Subject(**data)
        self.session.add(entity)
        self.session.flush()
        return entity

    def update_subject(self, subject_id: str, data: Dict[str, Any], user_id: Optional[str] = None) -> Optional[Subject]:
        """Update subject"""
        entity = self.session.get(Subject, subject_id)
        if entity and not entity.is_deleted:
            if user_id and entity.usersid != user_id:
                return None
            for key, value in data.items():
                if hasattr(entity, key):
                    setattr(entity, key, value)
            self.session.flush()
            return entity
        return None

    def delete_subject(self, subject_id: str, user_id: Optional[str] = None) -> bool:
        """Soft delete subject"""
        entity = self.session.get(Subject, subject_id)
        if entity and not entity.is_deleted:
            if user_id and entity.usersid != user_id:
                return False
            entity.is_deleted = True
            self.session.flush()
            return True
        return False

    def create_topic(self, data: Dict[str, Any]) -> Topic:
        """Create new topic"""
        entity = Topic(**data)
        self.session.add(entity)
        self.session.flush()
        return entity

    def update_topic(self, topic_id: str, data: Dict[str, Any], user_id: Optional[str] = None) -> Optional[Topic]:
        """Update topic"""
        entity = self.session.get(Topic, topic_id)
        if entity and not entity.is_deleted:
            if user_id:
                subject = self.session.get(Subject, entity.subject_id)
                if not subject or subject.is_deleted or subject.usersid != user_id:
                    return None
                if "subject_id" in data:
                    new_subject = self.session.get(Subject, data["subject_id"])
                    if not new_subject or new_subject.is_deleted or new_subject.usersid != user_id:
                        return None
            for key, value in data.items():
                if hasattr(entity, key):
                    setattr(entity, key, value)
            self.session.flush()
            return entity
        return None

    def delete_topic(self, topic_id: str, user_id: Optional[str] = None) -> bool:
        """Soft delete topic"""
        entity = self.session.get(Topic, topic_id)
        if entity and not entity.is_deleted:
            if user_id:
                subject = self.session.get(Subject, entity.subject_id)
                if not subject or subject.is_deleted or subject.usersid != user_id:
                    return False
            entity.is_deleted = True
            self.session.flush()
            return True
        return False
