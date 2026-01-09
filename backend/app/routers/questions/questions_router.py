"""
Questions Router
Handles question-related endpoints
"""
from fastapi import APIRouter, Depends, Query, HTTPException, status, Request, Body, UploadFile, File
from fastapi.responses import StreamingResponse
from typing import List, Optional
import logging
from datetime import datetime
from pathlib import Path
import uuid as uuid_lib

from app.schemas.questions.question import (
    QuestionCreate,
    QuestionUpdate,
    QuestionResponse,
    QuestionSearchRequest,
    AIQuestionGenerateRequest
)
from app.schemas.shared.common import PaginatedResponse
from app.services.questions.question_service import QuestionService
from app.dependencies import get_question_service, TeacherUser, DBSession
from app.models.shared.base import generate_uuid
from app.utils.storage.minio_client import upload_bytes
from app.utils.llm.exceptions import NoAvailableProviderError

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/questions", tags=["Questions"])


# DEBUG: Endpoint to check raw request body
@router.post("/debug-create")
async def debug_create_question(request: Request):
    """Debug endpoint to see raw request body"""
    body = await request.json()
    logger.info(f"DEBUG create_question received body: {body}")
    return {"received": body, "keys": list(body.keys()) if isinstance(body, dict) else None}


@router.post("/upload-images")
async def upload_question_images(
    files: List[UploadFile] = File(...),
    current_user: TeacherUser = ...,
):
    """Upload one or more question images to MinIO and return public URLs."""
    if not files:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Danh sách file không được rỗng"
        )

    urls: List[str] = []
    for file in files:
        if not file.content_type or not file.content_type.startswith("image/"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Chỉ chấp nhận file ảnh (image/*)"
            )

        contents = await file.read()
        if len(contents) > 10 * 1024 * 1024:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Kích thước mỗi file tối đa 10MB"
            )

        file_ext = Path(file.filename).suffix if file.filename else ""
        if not file_ext:
            # Fallback extension for common image types
            if file.content_type == "image/png":
                file_ext = ".png"
            elif file.content_type in {"image/jpeg", "image/jpg"}:
                file_ext = ".jpg"
            elif file.content_type == "image/webp":
                file_ext = ".webp"
            else:
                file_ext = ".jpg"

        object_name = f"questions/{current_user.id}/{uuid_lib.uuid4()}{file_ext}"
        try:
            url = upload_bytes(
                data=contents,
                object_name=object_name,
                content_type=file.content_type,
            )
            urls.append(url)
        except Exception as e:
            logger.exception("Failed to upload question image")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Lỗi khi upload file: {str(e)}"
            )

    return {"urls": urls, "message": "Upload ảnh thành công"}


@router.post("", response_model=QuestionResponse)
async def create_question(
    request: QuestionCreate,
    db: DBSession,
    service: QuestionService = Depends(get_question_service),
    current_user: TeacherUser = None
):
    """Create a new question"""
    logger.info(f"create_question called with: {request.dict()}")
    data = request.dict()
    data["created_by"] = current_user.id
    question = service.create(data)
    db.commit()
    db.refresh(question)
    return question


@router.post("/bulk-create", response_model=List[QuestionResponse])
async def bulk_create_questions(
    requests: List[QuestionCreate],
    db: DBSession,
    service: QuestionService = Depends(get_question_service),
    current_user: TeacherUser = None
):
    """Create multiple questions at once"""
    if not requests:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Danh sách câu hỏi không được rỗng"
        )

    questions = []
    try:
        for request in requests:
            data = request.dict()
            data["created_by"] = current_user.id if current_user else None
            question = service.create(data)
            questions.append(question)

        db.commit()
        for question in questions:
            db.refresh(question)
        return questions
    except Exception as e:
        if db is not None:
            db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Lỗi khi tạo câu hỏi: {str(e)}"
        )


@router.get("/{question_id}", response_model=QuestionResponse)
async def get_question(
    question_id: str,
    service: QuestionService = Depends(get_question_service),
    current_user: TeacherUser = None
):
    """Get question by ID"""
    question = service.get_by_id(question_id)
    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy câu hỏi"
        )
    if current_user and current_user.role and current_user.role.value != "admin":
        if question.created_by != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Bạn không có quyền truy cập câu hỏi này"
            )
    return question


@router.put("/{question_id}", response_model=QuestionResponse)
async def update_question(
    question_id: str,
    request: QuestionUpdate,
    db: DBSession,
    service: QuestionService = Depends(get_question_service),
    current_user: TeacherUser = None
):
    """Update question"""
    existing = service.get_by_id(question_id)
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy câu hỏi"
        )
    if current_user and current_user.role and current_user.role.value != "admin":
        if existing.created_by != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Bạn không có quyền chỉnh sửa câu hỏi này"
            )
    data = {k: v for k, v in request.dict().items() if v is not None}
    question = service.update(question_id, data)
    if question:
        db.commit()
        db.refresh(question)
    return question


@router.delete("/{question_id}")
async def delete_question(
    question_id: str,
    db: DBSession,
    service: QuestionService = Depends(get_question_service),
    current_user: TeacherUser = None
):
    """Delete question"""
    existing = service.get_by_id(question_id)
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy câu hỏi"
        )
    if current_user and current_user.role and current_user.role.value != "admin":
        if existing.created_by != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Bạn không có quyền xóa câu hỏi này"
            )
    deleted = service.delete(question_id)
    if deleted:
        db.commit()
    return deleted


@router.get("", response_model=List[QuestionResponse])
async def search_questions(
    subject_id: Optional[str] = Query(None, description="Lọc theo môn học"),
    topic_id: Optional[str] = Query(None, description="Lọc theo chủ đề"),
    grade_id: Optional[str] = Query(None, description="Lọc theo khối lớp"),
    bloom_level: Optional[str] = Query(None, description="Lọc theo mức độ Bloom"),
    type: Optional[str] = Query(None, description="Lọc theo loại câu hỏi"),
    search: Optional[str] = Query(None, description="Tìm kiếm theo nội dung"),
    skip: int = Query(0, ge=0),
    limit: Optional[int] = Query(None, ge=1),
    service: QuestionService = Depends(get_question_service),
    current_user: TeacherUser = None
):
    """Tìm kiếm và lọc câu hỏi"""
    created_by = None
    if current_user and current_user.role and current_user.role.value != "admin":
        created_by = current_user.id
    return service.search(
        subject_id=subject_id,
        topic_id=topic_id,
        grade_id=grade_id,
        bloom_level=bloom_level,
        question_type=type,
        search_text=search,
        created_by=created_by,
        skip=skip,
        limit=limit
    )


@router.post("/generate-ai", response_model=List[QuestionResponse])
async def generate_questions_with_ai(
    request: AIQuestionGenerateRequest,
    db: DBSession,
    current_user: TeacherUser = None,
    use_react_agent: bool = Query(False, description="Sử dụng ReactAgent với iterative generation và evaluation")
):
    """
    Tạo câu hỏi sử dụng AI

    Hỗ trợ 2 mode tài liệu:
    - reference_library: Sử dụng GraphRAG với bộ tài liệu tham khảo đã có
    - upload: Sử dụng RAG thường với tài liệu upload

    Hỗ trợ 2 engine:
    - Standard (use_react_agent=false): Sử dụng LLMManager với single-shot generation
    - ReactAgent (use_react_agent=true): Sử dụng Langchain ReactAgent với iterative generation và evaluation
      + Sử dụng ChatGPT/OpenRouter để sinh câu hỏi
      + Sử dụng Gemini để đánh giá câu hỏi
      + Tự động regenerate nếu chưa đạt (max 2 lần)

    Câu hỏi được tạo chỉ trả về danh sách (không lưu DB). Người dùng sẽ chọn và lưu sau.
    """
    try:
        generated_questions = []

        if use_react_agent:
            try:
                # Use ReactAgent service (requires OpenRouter configuration)
                from app.services.questions.react_agent_question_service import ReactAgentQuestionService

                ai_service = ReactAgentQuestionService(db)
                logger.info("Using ReactAgent for question generation")
                generated_questions = ai_service.generate_questions_with_agent(
                    topic_id=request.topic_id,
                    bloom_level=request.bloom_level,
                    q_type=request.type,
                    num_questions=request.num_questions,
                    context=request.context,
                    user_query=request.user_query,
                    use_document=request.use_document,
                    document_mode=request.document_mode,
                    library_id=request.library_id,
                    document_content=request.document_content
                )
            except Exception as react_exc:
                # ReactAgent is optional; fall back to standard service if it fails (e.g., missing OPENROUTER_API_KEY).
                logger.warning(
                    "ReactAgent failed, falling back to standard AI service: %s",
                    react_exc,
                    exc_info=True,
                )
                generated_questions = []

        if not generated_questions:
            # Use standard AIQuestionService (LLMManager with provider fallback)
            from app.services.questions.ai_question_service import AIQuestionService

            logger.info("Using standard AI service for question generation")
            ai_service = AIQuestionService(db)
            generated_questions = ai_service.generate_questions(
                topic_id=request.topic_id,
                bloom_level=request.bloom_level,
                q_type=request.type,
                num_questions=request.num_questions,
                context=request.context,
                user_query=request.user_query,
                use_document=request.use_document,
                document_mode=request.document_mode,
                library_id=request.library_id,
                document_content=request.document_content
            )

        # Build preview response without persisting
        now = datetime.utcnow()
        preview_questions = []
        for q_data in generated_questions:
            answers = []
            for ans in q_data.get("answers") or []:
                answers.append({
                    "id": ans.get("id") or generate_uuid(),
                    "content": ans.get("content", ""),
                    "is_correct": bool(ans.get("is_correct")),
                    "description": ans.get("description"),
                })

            preview_questions.append({
                "id": q_data.get("id") or generate_uuid(),
                "content": q_data.get("content", ""),
                "topic_id": q_data.get("topic_id") or request.topic_id,
                "bloom_level": q_data.get("bloom_level") or request.bloom_level,
                "type": q_data.get("type") or request.type,
                "images": q_data.get("images"),
                "description": q_data.get("description"),
                "created_by": current_user.id if current_user else None,
                "created_at": now,
                "updated_at": now,
                "is_deleted": False,
                "answers": answers,
            })

        return preview_questions

    except HTTPException:
        raise
    except NoAvailableProviderError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=(
                "Chưa cấu hình AI provider. Vui lòng set ít nhất một trong các biến môi trường: "
                "GEMINI_API_KEY/GOOGLE_API_KEY, OPENROUTER_API_KEY, hoặc OPENAI_API_KEY rồi restart backend."
            ),
        )
    except Exception as e:
        if db is not None:
            db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Lỗi khi tạo câu hỏi bằng AI: {str(e)}"
        )


@router.post("/bulk-delete")
async def bulk_delete_questions(
    question_ids: List[str],
    db: DBSession,
    service: QuestionService = Depends(get_question_service),
    current_user: TeacherUser = None
):
    """Xóa mềm nhiều câu hỏi cùng lúc"""
    if not question_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Danh sách ID câu hỏi không được rỗng"
        )
    deleted_count = service.bulk_delete(question_ids)
    if deleted_count:
        db.commit()
    return {"deleted_count": deleted_count, "message": f"Đã xóa {deleted_count} câu hỏi"}


@router.post("/{question_id}/restore", response_model=QuestionResponse)
async def restore_question(
    question_id: str,
    db: DBSession,
    service: QuestionService = Depends(get_question_service),
    current_user: TeacherUser = None
):
    """Khôi phục câu hỏi đã xóa"""
    existing = service.get_by_id(question_id)
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy câu hỏi đã xóa"
        )
    if current_user and current_user.role and current_user.role.value != "admin":
        if existing.created_by != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Bạn không có quyền khôi phục câu hỏi này"
            )
    question = service.restore(question_id)
    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy câu hỏi đã xóa"
        )
    db.commit()
    db.refresh(question)
    return question


@router.post("/export-docx")
async def export_questions_docx(
    question_ids: List[str],
    service: QuestionService = Depends(get_question_service),
    current_user: TeacherUser = None
):
    """Export danh sách câu hỏi ra file DOCX"""
    from app.services.questions.question_export_service import QuestionExportService

    if not question_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Danh sách ID câu hỏi không được rỗng"
        )

    # Get questions
    questions = []
    for qid in question_ids:
        q = service.get_by_id(qid)
        if q:
            if current_user and current_user.role and current_user.role.value != "admin":
                if q.created_by != current_user.id:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Bạn không có quyền export câu hỏi này"
                    )
            questions.append(q)

    if not questions:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy câu hỏi nào"
        )

    # Generate DOCX
    export_service = QuestionExportService()
    docx_buffer = export_service.export_to_docx(questions)

    return StreamingResponse(
        docx_buffer,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": "attachment; filename=questions_export.docx"}
    )


@router.post("/export")
async def export_questions(
    question_ids: List[str] = Body(...),
    format: str = Query("docx", description="docx, json, excel"),
    service: QuestionService = Depends(get_question_service),
    current_user: TeacherUser = None
):
    """Export danh sách câu hỏi ra file JSON, Excel hoặc DOCX"""
    from app.services.questions.question_export_service import QuestionExportService

    if not question_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Danh sách ID câu hỏi không được rỗng"
        )

    questions = []
    for qid in question_ids:
        q = service.get_by_id(qid)
        if q:
            if current_user and current_user.role and current_user.role.value != "admin":
                if q.created_by != current_user.id:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Bạn không có quyền export câu hỏi này"
                    )
            questions.append(q)

    if not questions:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy câu hỏi nào"
        )

    export_service = QuestionExportService()
    fmt = format.lower()
    if fmt == "docx":
        buffer = export_service.export_to_docx(questions)
        media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        filename = "questions_export.docx"
    elif fmt == "json":
        buffer = export_service.export_to_json(questions)
        media_type = "application/json"
        filename = "questions_export.json"
    elif fmt in {"excel", "xlsx"}:
        buffer = export_service.export_to_excel(questions)
        media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        filename = "questions_export.xlsx"
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Định dạng không được hỗ trợ. Chỉ hỗ trợ: docx, json, excel"
        )

    return StreamingResponse(
        buffer,
        media_type=media_type,
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
