"""
Exam Models - Question Bank Management
Only for teacher's exam paper creation, not for student submissions
"""
from datetime import datetime
from typing import List, Optional

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    Float,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.ext.hybrid import hybrid_property

from app.utils.db.base import Base
from app.models.shared.base import generate_uuid


class Exam(Base):
    """
    Exam Paper - Teacher's question bank
    Represents a collection of questions organized as an exam
    """
    __tablename__ = "exams"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    teacher_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"), nullable=False)
    subject_id: Mapped[str] = mapped_column(String, ForeignKey("subjects.id"), nullable=False)
    grade_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("grades.id"), nullable=True)
    grade_level: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    duration: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_deleted: Mapped[Optional[bool]] = mapped_column(Boolean, default=False, nullable=True)
    created_at: Mapped[Optional[datetime]] = mapped_column(DateTime, default=datetime.utcnow, nullable=True)
    updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=True)

    # Relationships
    teacher: Mapped["User"] = relationship("User", foreign_keys=[teacher_id])
    subject_rel: Mapped["Subject"] = relationship("Subject")
    exam_questions: Mapped[List["ExamQuestion"]] = relationship(
        "ExamQuestion",
        back_populates="exam",
        cascade="all, delete-orphan",
        order_by="ExamQuestion.display_order"
    )

    @hybrid_property
    def subject(self) -> Optional[str]:
        """Return subject name"""
        if self.subject_rel:
            return self.subject_rel.name
        return None


class ExamQuestion(Base):
    """
    Questions in an Exam Paper
    Links questions to an exam with ordering and points
    """
    __tablename__ = "exam_questions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    exam_id: Mapped[str] = mapped_column(String, ForeignKey("exams.id", ondelete="CASCADE"), nullable=False)
    question_id: Mapped[str] = mapped_column(String, ForeignKey("questions.id"), nullable=False)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)
    points: Mapped[Optional[float]] = mapped_column(Float, default=1.0, nullable=True)

    # Relationships
    exam: Mapped["Exam"] = relationship("Exam", back_populates="exam_questions")
    question: Mapped["Question"] = relationship("Question")
