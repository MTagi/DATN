"""
Chat Router
Handles Q&A Agent and chat history endpoints
"""
import logging
from datetime import datetime
from fastapi import APIRouter, Depends, Query, HTTPException, status
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import select
from pydantic import BaseModel

from app.dependencies import TeacherUser, DBSession
from app.models import ChatbotChatHistory
from app.models.shared.base import generate_uuid

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["Chat"])


# ==================== Schemas ====================

class ChatMessageRequest(BaseModel):
    message: str
    library_id: Optional[str] = None  # Optional: use document library for RAG


class ChatMessageResponse(BaseModel):
    id: str
    role: str
    message: str
    created_at: datetime

    class Config:
        from_attributes = True


class ChatAnswerResponse(BaseModel):
    answer: str
    question: str
    sources: dict


class ChatHistoryResponse(BaseModel):
    messages: List[ChatMessageResponse]
    total: int


class SuggestionsResponse(BaseModel):
    suggestions: List[str]


# ==================== Endpoints ====================

@router.post("/ask", response_model=ChatAnswerResponse)
async def ask_question(
    request: ChatMessageRequest,
    db: DBSession,
    current_user: TeacherUser
):
    """
    Hỏi đáp với AI Agent.
    Agent sẽ tự động lấy context từ database và trả lời câu hỏi.

    Nếu truyền library_id, Agent sẽ sử dụng thêm context từ bộ tài liệu tham khảo.
    """
    from app.services.chat.qa_agent_service import QAAgentService

    # Create agent with teacher context
    agent = QAAgentService(db, teacher_id=current_user.id)

    # Get answer
    result = agent.answer(
        question=request.message,
        library_id=request.library_id,
        include_stats=True
    )

    # Save to chat history
    try:
        # Save user message
        user_msg = ChatbotChatHistory(
            id=generate_uuid(),
            user_id=current_user.id,
            role="user",
            message=request.message
        )
        db.add(user_msg)

        # Save bot response
        bot_msg = ChatbotChatHistory(
            id=generate_uuid(),
            user_id=current_user.id,
            role="bot",
            message=result["answer"]
        )
        db.add(bot_msg)
        db.commit()
    except Exception as e:
        logger.warning(f"Failed to save chat history: {e}")
        db.rollback()

    return ChatAnswerResponse(
        answer=result["answer"],
        question=result["question"],
        sources=result.get("sources", {})
    )


@router.get("/history", response_model=ChatHistoryResponse)
async def get_chat_history(
    db: DBSession,
    current_user: TeacherUser,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100)
):
    """Lấy lịch sử chat của user"""
    # Get messages
    stmt = (
        select(ChatbotChatHistory)
        .where(ChatbotChatHistory.user_id == current_user.id)
        .order_by(ChatbotChatHistory.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    messages = db.execute(stmt).scalars().all()

    # Get total count
    count_stmt = (
        select(ChatbotChatHistory)
        .where(ChatbotChatHistory.user_id == current_user.id)
    )
    total = len(db.execute(count_stmt).scalars().all())

    # Reverse to show oldest first in conversation view
    messages = list(reversed(messages))

    return ChatHistoryResponse(
        messages=[ChatMessageResponse.model_validate(m) for m in messages],
        total=total
    )


@router.delete("/history")
async def clear_chat_history(
    db: DBSession,
    current_user: TeacherUser
):
    """Xóa toàn bộ lịch sử chat của user"""
    stmt = (
        select(ChatbotChatHistory)
        .where(ChatbotChatHistory.user_id == current_user.id)
    )
    messages = db.execute(stmt).scalars().all()

    for msg in messages:
        db.delete(msg)

    db.commit()

    return {"message": "Đã xóa lịch sử chat", "deleted_count": len(messages)}


@router.get("/suggestions", response_model=SuggestionsResponse)
async def get_suggestions(
    db: DBSession,
    current_user: TeacherUser
):
    """Lấy gợi ý câu hỏi cho user"""
    from app.services.chat.qa_agent_service import QAAgentService

    agent = QAAgentService(db, teacher_id=current_user.id)
    suggestions = agent.get_suggestions()

    return SuggestionsResponse(suggestions=suggestions)


@router.post("/quick-stats")
async def get_quick_stats(
    db: DBSession,
    current_user: TeacherUser
):
    """
    Lấy thống kê nhanh cho dashboard.
    Không sử dụng LLM, chỉ query database.
    """
    from sqlalchemy import func
    from app.models import Question, Exam, DocumentLibrary

    try:
        # Question count
        q_count = db.execute(
            select(func.count(Question.id))
            .where(Question.created_by == current_user.id)
            .where(Question.is_deleted == False)
        ).scalar() or 0

        # Exam count
        exam_count = db.execute(
            select(func.count(Exam.id))
            .where(Exam.teacher_id == current_user.id)
        ).scalar() or 0

        # Library count
        library_count = db.execute(
            select(func.count(DocumentLibrary.id))
            .where(DocumentLibrary.teacher_id == current_user.id)
        ).scalar() or 0

        # Question by bloom level
        bloom_stats = db.execute(
            select(Question.bloom_level, func.count(Question.id))
            .where(Question.created_by == current_user.id)
            .where(Question.is_deleted == False)
            .group_by(Question.bloom_level)
        ).all()

        bloom_distribution = {level: count for level, count in bloom_stats if level}

        return {
            "questions": q_count,
            "exams": exam_count,
            "libraries": library_count,
            "bloom_distribution": bloom_distribution
        }

    except Exception as e:
        logger.error(f"Error getting quick stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Lỗi khi lấy thống kê"
        )
