"""Question Schemas"""
import json
from pydantic import BaseModel, field_validator
from typing import List, Optional
from datetime import datetime

class AnswerOptionBase(BaseModel):
    content: str
    is_correct: bool
    description: Optional[str] = None

class AnswerOptionCreate(AnswerOptionBase):
    pass

class AnswerOptionResponse(AnswerOptionBase):
    id: str

    class Config:
        from_attributes = True

class QuestionBase(BaseModel):
    content: str
    topic_id: str
    bloom_level: str  # remember, understand, apply, analyze, evaluate, create
    type: str = "single_choice"  # single_choice, multi_choice, true_false
    images: Optional[List[str]] = None
    description: Optional[str] = None

    @field_validator("images", mode="before")
    @classmethod
    def normalize_images(cls, value):
        if value is None:
            return None
        if isinstance(value, list):
            cleaned = [str(item).strip() for item in value if item is not None and str(item).strip()]
            return cleaned
        if isinstance(value, str):
            raw = value.strip()
            if not raw:
                return None
            try:
                parsed = json.loads(raw)
                if isinstance(parsed, list):
                    cleaned = [str(item).strip() for item in parsed if item is not None and str(item).strip()]
                    return cleaned
            except Exception:
                pass
            return [raw]
        return None

class QuestionCreate(QuestionBase):
    answers: List[AnswerOptionCreate]

class QuestionUpdate(BaseModel):
    content: Optional[str] = None
    topic_id: Optional[str] = None
    bloom_level: Optional[str] = None
    type: Optional[str] = None
    images: Optional[List[str]] = None
    description: Optional[str] = None
    answers: Optional[List[AnswerOptionCreate]] = None

    @field_validator("images", mode="before")
    @classmethod
    def normalize_images(cls, value):
        if value is None:
            return None
        if isinstance(value, list):
            cleaned = [str(item).strip() for item in value if item is not None and str(item).strip()]
            return cleaned
        if isinstance(value, str):
            raw = value.strip()
            if not raw:
                return None
            try:
                parsed = json.loads(raw)
                if isinstance(parsed, list):
                    cleaned = [str(item).strip() for item in parsed if item is not None and str(item).strip()]
                    return cleaned
            except Exception:
                pass
            return [raw]
        return None

class QuestionResponse(QuestionBase):
    id: str
    created_by: Optional[str]
    created_at: datetime
    updated_at: datetime
    is_deleted: bool
    answers: List[AnswerOptionResponse]

    class Config:
        from_attributes = True

class QuestionSearchRequest(BaseModel):
    topic_id: Optional[str] = None
    bloom_level: Optional[str] = None
    type: Optional[str] = None
    skip: int = 0
    limit: int = 20


class AIQuestionGenerateRequest(BaseModel):
    """Request schema for AI question generation"""
    topic_id: str
    bloom_level: str  # remember, understand, apply, analyze, evaluate, create
    type: str = "single_choice"  # single_choice, multi_choice, true_false
    num_questions: int = 1  # Number of questions to generate
    context: Optional[str] = None  # Additional context/topic details
    user_query: Optional[str] = None  # Mô tả prompt người dùng (tùy chọn)

    # Document mode for RAG-based generation
    use_document: bool = False  # Whether to use document for context
    document_mode: Optional[str] = None  # "reference_library" or "upload"
    library_id: Optional[str] = None  # ID of reference library (for GraphRAG)
    document_content: Optional[str] = None  # Uploaded document content (for regular RAG)
