"""
Exam Service
Business logic and data access layer for Exam (Question Bank)
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session, selectinload
from sqlalchemy import select, func, and_, or_
from app.models import Exam, ExamQuestion, Question
from app.models.shared.base import generate_uuid


class ExamService:
    """Service for Exam business logic and data access"""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, id: str) -> Optional[Exam]:
        """Get Exam by ID"""
        return self.session.get(Exam, id)

    def get_all(
        self,
        teacher_id: Optional[str] = None,
        subject_id: Optional[str] = None,
        search: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
        include_question_stats: bool = False
    ) -> List[Exam]:
        """Get all Exams with filters and pagination"""
        stmt = select(Exam).where(Exam.is_deleted == False)

        # Apply filters
        if teacher_id:
            stmt = stmt.where(Exam.teacher_id == teacher_id)
        if subject_id:
            stmt = stmt.where(Exam.subject_id == subject_id)
        if search:
            search_pattern = f"%{search}%"
            stmt = stmt.where(
                or_(
                    Exam.title.ilike(search_pattern),
                    Exam.description.ilike(search_pattern)
                )
            )

        # Pagination
        stmt = stmt.offset(skip).limit(limit).order_by(Exam.created_at.desc())

        result = self.session.execute(stmt)
        exams = list(result.scalars().all())

        if include_question_stats and exams:
            exam_ids = [exam.id for exam in exams]
            stats = (
                self.session.query(
                    ExamQuestion.exam_id,
                    func.count(ExamQuestion.id).label("question_count"),
                    func.coalesce(func.sum(ExamQuestion.points), 0).label("total_points"),
                )
                .filter(ExamQuestion.exam_id.in_(exam_ids))
                .group_by(ExamQuestion.exam_id)
                .all()
            )
            stats_map = {row.exam_id: row for row in stats}
            for exam in exams:
                row = stats_map.get(exam.id)
                exam.question_count = int(row.question_count) if row else 0
                exam.total_points = float(row.total_points) if row else 0.0

        return exams

    def get_by_id_with_questions(self, id: str) -> Optional[Exam]:
        """Get Exam by ID with questions + answers preloaded"""
        stmt = (
            select(Exam)
            .options(
                selectinload(Exam.exam_questions)
                .selectinload(ExamQuestion.question)
                .selectinload(Question.answers)
            )
            .where(Exam.id == id)
        )
        result = self.session.execute(stmt)
        return result.scalars().first()

    def create(self, teacher_id: str, data: Dict[str, Any]) -> Exam:
        """
        Create new Exam
        data should include: title, subject_id, description, questions (list)
        """
        # Extract questions data
        questions_data = data.pop('questions', [])

        # Create exam
        exam = Exam(
            id=generate_uuid(),
            teacher_id=teacher_id,
            **data
        )
        self.session.add(exam)
        self.session.flush()

        # Add questions to exam
        if questions_data:
            self._add_questions_to_exam(exam.id, questions_data)

        return exam

    def update(self, id: str, data: Dict[str, Any]) -> Optional[Exam]:
        """Update Exam"""
        exam = self.get_by_id(id)
        if not exam:
            return None

        # Extract questions data
        questions_data = data.pop('questions', None)

        # Update basic fields
        for key, value in data.items():
            if hasattr(exam, key) and key not in ['id', 'teacher_id', 'created_at']:
                setattr(exam, key, value)

        # Update questions if provided
        if questions_data is not None:
            # Remove existing questions
            self.session.query(ExamQuestion).filter(
                ExamQuestion.exam_id == id
            ).delete()

            # Add new questions
            self._add_questions_to_exam(id, questions_data)

        self.session.flush()
        return exam

    def delete(self, id: str) -> bool:
        """Soft delete Exam"""
        exam = self.get_by_id(id)
        if exam:
            exam.is_deleted = True
            self.session.flush()
            return True
        return False

    def hard_delete(self, id: str) -> bool:
        """Hard delete Exam (permanent)"""
        exam = self.get_by_id(id)
        if exam:
            self.session.delete(exam)
            self.session.flush()
            return True
        return False

    def _add_questions_to_exam(self, exam_id: str, questions_data: List[Dict[str, Any]]):
        """Helper method to add questions to an exam"""
        for q_data in questions_data:
            exam_question = ExamQuestion(
                exam_id=exam_id,
                question_id=q_data['question_id'],
                display_order=q_data.get('display_order', 0),
                points=q_data.get('points', 1.0)
            )
            self.session.add(exam_question)

    def get_exam_stats(self, id: str) -> Optional[Dict[str, Any]]:
        """Get exam statistics (question count, total points, etc.)"""
        exam = self.get_by_id(id)
        if not exam:
            return None

        # Count questions and sum points
        result = self.session.query(
            func.count(ExamQuestion.id).label('question_count'),
            func.sum(ExamQuestion.points).label('total_points')
        ).filter(ExamQuestion.exam_id == id).first()

        return {
            'id': exam.id,
            'title': exam.title,
            'question_count': result.question_count or 0,
            'total_points': float(result.total_points or 0)
        }

    def duplicate_exam(self, id: str, new_title: Optional[str] = None) -> Optional[Exam]:
        """Create a copy of an existing exam"""
        original = self.get_by_id(id)
        if not original:
            return None

        # Create new exam with same data
        new_exam = Exam(
            id=generate_uuid(),
            teacher_id=original.teacher_id,
            subject_id=original.subject_id,
            grade_id=original.grade_id,
            grade_level=original.grade_level,
            duration=original.duration,
            title=new_title or f"{original.title} (Copy)",
            description=original.description
        )
        self.session.add(new_exam)
        self.session.flush()

        # Copy questions
        for exam_q in original.exam_questions:
            new_exam_q = ExamQuestion(
                exam_id=new_exam.id,
                question_id=exam_q.question_id,
                display_order=exam_q.display_order,
                points=exam_q.points
            )
            self.session.add(new_exam_q)

        self.session.flush()
        return new_exam
