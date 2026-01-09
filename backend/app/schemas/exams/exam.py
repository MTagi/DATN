"""Exam Schemas - Question Bank Management"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime
from app.schemas.questions.question import QuestionResponse


class ExamQuestionBase(BaseModel):
    """Base schema for exam question"""
    question_id: str
    display_order: int
    points: float = Field(default=1.0, ge=0)


class ExamQuestionCreate(ExamQuestionBase):
    """Schema for creating an exam question"""
    pass


class ExamQuestionUpdate(BaseModel):
    """Schema for updating an exam question"""
    display_order: Optional[int] = None
    points: Optional[float] = Field(default=None, ge=0)


class ExamQuestionResponse(ExamQuestionBase):
    """Schema for exam question response"""
    id: str
    exam_id: str

    class Config:
        from_attributes = True


class ExamBase(BaseModel):
    """Base schema for exam"""
    title: str = Field(..., min_length=1, max_length=255)
    subject_id: str
    grade_id: Optional[str] = None
    grade_level: Optional[int] = None
    duration: Optional[int] = None
    description: Optional[str] = None


class ExamCreate(ExamBase):
    """Schema for creating an exam"""
    questions: List[ExamQuestionCreate] = Field(default_factory=list)


class ExamUpdate(BaseModel):
    """Schema for updating an exam"""
    title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    subject_id: Optional[str] = None
    grade_id: Optional[str] = None
    grade_level: Optional[int] = None
    duration: Optional[int] = None
    description: Optional[str] = None
    questions: Optional[List[ExamQuestionCreate]] = None


class ExamResponse(ExamBase):
    """Schema for exam response"""
    id: str
    teacher_id: str
    is_deleted: bool
    created_at: datetime
    updated_at: datetime
    exam_questions: List[ExamQuestionResponse] = Field(default_factory=list)
    subject: Optional[str] = None  # Subject name from relationship
    question_count: Optional[int] = None
    questions: Optional[List[QuestionResponse]] = None

    class Config:
        from_attributes = True


class ExamListResponse(BaseModel):
    """Schema for exam list response"""
    id: str
    title: str
    subject_id: str
    subject: Optional[str] = None
    grade_id: Optional[str] = None
    grade_level: Optional[int] = None
    duration: Optional[int] = None
    teacher_id: str
    question_count: int = 0
    total_points: float = 0
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ExamSearchRequest(BaseModel):
    """Schema for exam search request"""
    subject_id: Optional[str] = None
    teacher_id: Optional[str] = None
    search: Optional[str] = None  # Search in title/description
    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=20, ge=1, le=100)


class AIExamRequirement(BaseModel):
    """Requirement item for AI exam generation"""
    text: str = Field(..., min_length=1)
    count: int = Field(default=1, ge=1, le=50)


class AIExamGenerateRequest(BaseModel):
    """Schema for AI exam generation"""
    title: str = Field(..., min_length=1)
    subject_id: str
    description: Optional[str] = None
    topic_ids: List[str] = Field(description="List of topic IDs to include")
    grade_id: str
    num_questions: int = Field(default=10, ge=1, le=50)
    requirements: Optional[List[AIExamRequirement]] = Field(
        default=None,
        description="Ma trận yêu cầu dạng (text, count) để chọn câu hỏi theo embedding"
    )
    difficulty_distribution: Optional[Dict[str, int]] = Field(
        default=None,
        description="Ma trận đề theo Bloom levels, e.g. {'remember': 2, 'understand': 3, 'apply': 5}"
    )
    auto_generate_if_missing: bool = Field(
        default=False,
        description="Tự động tạo câu hỏi mới nếu ngân hàng không đủ"
    )
    requirement_text: Optional[str] = Field(
        default=None,
        description="Yêu cầu mô tả để tìm câu hỏi phù hợp (sử dụng embedding matching)"
    )


class AIQuestionSuggestRequest(BaseModel):
    """Schema for AI question suggestions for existing exam"""
    num_questions: int = Field(default=5, ge=1, le=20)
    preferred_topics: Optional[List[str]] = Field(
        default=None,
        description="Preferred topic IDs"
    )
    difficulty_level: Optional[str] = Field(
        default=None,
        description="Bloom level: remember, understand, apply, analyze, evaluate, create"
    )
    search_text: Optional[str] = Field(
        default=None,
        description="Yêu cầu mô tả để tìm câu hỏi phù hợp (embedding matching)"
    )
