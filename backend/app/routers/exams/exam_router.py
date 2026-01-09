"""
Exam Router
Handles exam-related endpoints for question bank management
"""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from typing import List
from sqlalchemy.orm import Session

from app.schemas.exams.exam import (
    ExamCreate,
    ExamUpdate,
    ExamResponse,
    ExamListResponse,
    ExamSearchRequest,
    AIExamGenerateRequest,
    AIQuestionSuggestRequest
)
from app.services.exams.exam_service import ExamService
from app.dependencies import TeacherUser, DBSession
from app.database import get_db

router = APIRouter(prefix="/exams", tags=["Exams"])


def get_exam_service(db: Session = Depends(get_db)) -> ExamService:
    """Dependency to get ExamService"""
    return ExamService(db)


@router.post("", response_model=ExamResponse, status_code=status.HTTP_201_CREATED)
async def create_exam(
    request: ExamCreate,
    db: DBSession,
    service: ExamService = Depends(get_exam_service),
    current_user: TeacherUser = None
):
    """
    Create a new exam (question bank)
    Only teachers can create exams
    """
    data = request.model_dump()
    exam = service.create(teacher_id=current_user.id, data=data)
    db.commit()
    db.refresh(exam)
    return exam


@router.get("/{exam_id}", response_model=ExamResponse)
async def get_exam(
    exam_id: str,
    include_questions: bool = Query(False, description="Include full questions with answers"),
    service: ExamService = Depends(get_exam_service),
    current_user: TeacherUser = None
):
    """Get exam by ID"""
    exam = service.get_by_id_with_questions(exam_id) if include_questions else service.get_by_id(exam_id)
    if not exam:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exam not found"
        )

    # Check ownership (only owner or admin can view)
    if exam.teacher_id != current_user.id and current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this exam"
        )

    if include_questions:
        exam.questions = [exam_q.question for exam_q in exam.exam_questions]

    return exam


@router.get("", response_model=List[ExamListResponse])
async def list_exams(
    subject_id: str = Query(None),
    search: str = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    service: ExamService = Depends(get_exam_service),
    current_user: TeacherUser = None
):
    """
    List exams with filters
    Teachers see only their own exams, admins see all
    """
    teacher_id = None if current_user.role.value == "admin" else current_user.id

    exams = service.get_all(
        teacher_id=teacher_id,
        subject_id=subject_id,
        search=search,
        skip=skip,
        limit=limit,
        include_question_stats=True
    )
    return exams


@router.put("/{exam_id}", response_model=ExamResponse)
async def update_exam(
    exam_id: str,
    request: ExamUpdate,
    db: DBSession,
    service: ExamService = Depends(get_exam_service),
    current_user: TeacherUser = None
):
    """Update exam"""
    # Check if exam exists and user has permission
    exam = service.get_by_id(exam_id)
    if not exam:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exam not found"
        )

    if exam.teacher_id != current_user.id and current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this exam"
        )

    # Update exam
    data = request.model_dump(exclude_unset=True)
    updated_exam = service.update(exam_id, data)

    if not updated_exam:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update exam"
        )

    db.commit()
    db.refresh(updated_exam)
    return updated_exam


@router.delete("/{exam_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_exam(
    exam_id: str,
    db: DBSession,
    service: ExamService = Depends(get_exam_service),
    current_user: TeacherUser = None
):
    """Xóa đề thi (xóa cứng - vĩnh viễn)"""
    # Check if exam exists and user has permission
    exam = service.get_by_id(exam_id)
    if not exam:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exam not found"
        )

    if exam.teacher_id != current_user.id and current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this exam"
        )

    # Hard delete exam
    success = service.hard_delete(exam_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete exam"
        )
    db.commit()


@router.get("/{exam_id}/stats")
async def get_exam_stats(
    exam_id: str,
    service: ExamService = Depends(get_exam_service),
    current_user: TeacherUser = None
):
    """Get exam statistics (question count, total points)"""
    exam = service.get_by_id(exam_id)
    if not exam:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exam not found"
        )

    if exam.teacher_id != current_user.id and current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this exam"
        )

    stats = service.get_exam_stats(exam_id)
    return stats


@router.post("/{exam_id}/duplicate", response_model=ExamResponse)
async def duplicate_exam(
    exam_id: str,
    db: DBSession,
    new_title: str = Query(None, description="Title for the duplicated exam"),
    service: ExamService = Depends(get_exam_service),
    current_user: TeacherUser = None
):
    """Duplicate an existing exam"""
    # Check if exam exists and user has permission
    exam = service.get_by_id(exam_id)
    if not exam:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exam not found"
        )

    if exam.teacher_id != current_user.id and current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to duplicate this exam"
        )

    # Duplicate exam
    new_exam = service.duplicate_exam(exam_id, new_title)
    if not new_exam:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to duplicate exam"
        )

    db.commit()
    db.refresh(new_exam)
    return new_exam


@router.post("/generate-ai", status_code=status.HTTP_201_CREATED)
async def generate_exam_with_ai(
    request: AIExamGenerateRequest,
    db: Session = Depends(get_db),
    current_user: TeacherUser = None
):
    """
    Tạo đề thi tự động sử dụng AI

    - Sử dụng embedding để tìm câu hỏi phù hợp nhất từ ngân hàng
    - Hỗ trợ ma trận đề theo Bloom's taxonomy
    - Có thể tự động tạo câu hỏi mới nếu ngân hàng không đủ

    Returns:
        exam: Đề thi đã tạo
        report: Báo cáo chi tiết (số câu tìm được, tạo mới, thiếu)
    """
    from app.services.exams.ai_exam_service import AIExamService

    ai_service = AIExamService(db)

    try:
        # Generate exam with embedding-based selection
        exam, report = ai_service.generate_exam(
            teacher_id=current_user.id,
            title=request.title,
            subject_id=request.subject_id,
            topic_ids=request.topic_ids,
            grade_id=request.grade_id,
            num_questions=request.num_questions,
            description=request.description,
            difficulty_distribution=request.difficulty_distribution,
            auto_generate_if_missing=getattr(request, 'auto_generate_if_missing', False),
            requirement_text=getattr(request, 'requirement_text', None),
            requirements=getattr(request, 'requirements', None)
        )

        db.commit()
        db.refresh(exam)

        return {
            "exam": ExamResponse.model_validate(exam),
            "report": report
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Lỗi khi tạo đề thi bằng AI: {str(e)}"
        )


@router.post("/{exam_id}/suggest-questions")
async def suggest_questions_for_exam(
    exam_id: str,
    request: AIQuestionSuggestRequest,
    db: Session = Depends(get_db),
    current_user: TeacherUser = None
):
    """
    Get AI suggestions for additional questions to add to exam

    Returns a list of suggested questions with metadata
    These suggestions are NOT automatically added to the exam
    """
    from app.services.exams.ai_exam_service import AIExamService

    # Check if exam exists and user has permission
    service = ExamService(db)
    exam = service.get_by_id(exam_id)
    if not exam:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exam not found"
        )

    if exam.teacher_id != current_user.id and current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to modify this exam"
        )

    # Get suggestions
    ai_service = AIExamService(db)

    try:
        suggestions = ai_service.suggest_questions_for_exam(
            exam_id=exam_id,
            num_questions=request.num_questions,
            preferred_topics=request.preferred_topics,
            difficulty_level=request.difficulty_level,
            search_text=request.search_text
        )

        return {
            "exam_id": exam_id,
            "suggestions": suggestions,
            "note": "Các câu hỏi gợi ý chưa được thêm vào đề thi. Sử dụng PUT /exams/{id} để thêm câu hỏi."
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Lỗi khi gợi ý câu hỏi: {str(e)}"
        )


@router.get("/{exam_id}/export-docx")
async def export_exam_docx(
    exam_id: str,
    include_answers: bool = Query(True, description="Bao gồm đáp án trong file export"),
    service: ExamService = Depends(get_exam_service),
    current_user: TeacherUser = None
):
    """Export đề thi ra file DOCX"""
    from fastapi.responses import StreamingResponse
    from app.services.exams.exam_export_service import ExamExportService

    # Check if exam exists and user has permission
    exam = service.get_by_id(exam_id)
    if not exam:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Exam not found"
        )

    if exam.teacher_id != current_user.id and current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to export this exam"
        )

    # Generate DOCX
    export_service = ExamExportService()
    docx_buffer = export_service.export_to_docx(exam, include_answers=include_answers)

    filename = f"exam_{exam.title.replace(' ', '_')}.docx"
    return StreamingResponse(
        docx_buffer,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
