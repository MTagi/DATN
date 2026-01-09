"""
Taxonomy Router
Handles taxonomy-related endpoints (subjects, grades, topics)
"""
from fastapi import APIRouter, Depends, Query, HTTPException, status
from typing import List, Optional

from app.schemas.taxonomy.taxonomy import (
    SubjectResponse,
    GradeResponse,
    TopicResponse,
    SubjectCreate,
    SubjectUpdate,
    GradeCreate,
    GradeUpdate,
    TopicCreate,
    TopicUpdate,
)
from app.services.taxonomy.taxonomy_service import TaxonomyService
from app.dependencies import get_db, TeacherUser
from sqlalchemy.orm import Session
from app.models.shared.base import generate_uuid

router = APIRouter(tags=["Taxonomy"])


def get_taxonomy_service(db: Session = Depends(get_db)) -> TaxonomyService:
    return TaxonomyService(db)


@router.get("/subjects", response_model=List[SubjectResponse])
async def get_subjects(
    service: TaxonomyService = Depends(get_taxonomy_service),
    current_user: TeacherUser = None
):
    """Get all subjects"""
    user_id = None
    if current_user and current_user.role and current_user.role.value != "admin":
        user_id = current_user.id
    return service.get_all_subjects(user_id=user_id)


@router.post("/subjects", response_model=SubjectResponse, status_code=status.HTTP_201_CREATED)
async def create_subject(
    request: SubjectCreate,
    service: TaxonomyService = Depends(get_taxonomy_service),
    current_user: TeacherUser = None,
    db: Session = Depends(get_db)
):
    """Create subject"""
    data = request.model_dump()
    if not data.get("id"):
        data["id"] = generate_uuid()
    if current_user:
        data["usersid"] = current_user.id
    subject = service.create_subject(data)
    db.commit()
    db.refresh(subject)
    return subject


@router.put("/subjects/{subject_id}", response_model=SubjectResponse)
async def update_subject(
    subject_id: str,
    request: SubjectUpdate,
    service: TaxonomyService = Depends(get_taxonomy_service),
    current_user: TeacherUser = None,
    db: Session = Depends(get_db)
):
    """Update subject"""
    data = {k: v for k, v in request.model_dump().items() if v is not None}
    user_id = None
    if current_user and current_user.role and current_user.role.value != "admin":
        user_id = current_user.id
    subject = service.update_subject(subject_id, data, user_id=user_id)
    if not subject:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found"
        )
    db.commit()
    db.refresh(subject)
    return subject


@router.delete("/subjects/{subject_id}")
async def delete_subject(
    subject_id: str,
    service: TaxonomyService = Depends(get_taxonomy_service),
    current_user: TeacherUser = None,
    db: Session = Depends(get_db)
):
    """Soft delete subject"""
    user_id = None
    if current_user and current_user.role and current_user.role.value != "admin":
        user_id = current_user.id
    deleted = service.delete_subject(subject_id, user_id=user_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subject not found"
        )
    db.commit()
    return {"message": "Subject deleted"}


@router.get("/grades", response_model=List[GradeResponse])
async def get_grades(
    service: TaxonomyService = Depends(get_taxonomy_service),
    current_user: TeacherUser = None
):
    """Get all grades"""
    user_id = None
    if current_user and current_user.role and current_user.role.value != "admin":
        user_id = current_user.id
    return service.get_all_grades(user_id=user_id)


@router.post("/grades", response_model=GradeResponse, status_code=status.HTTP_201_CREATED)
async def create_grade(
    request: GradeCreate,
    service: TaxonomyService = Depends(get_taxonomy_service),
    current_user: TeacherUser = None,
    db: Session = Depends(get_db)
):
    """Create grade"""
    data = request.model_dump()
    if not data.get("id"):
        data["id"] = generate_uuid()
    if current_user and current_user.role and current_user.role.value != "admin":
        data["usersid"] = current_user.id
    grade = service.create_grade(data)
    db.commit()
    db.refresh(grade)
    return grade


@router.put("/grades/{grade_id}", response_model=GradeResponse)
async def update_grade(
    grade_id: str,
    request: GradeUpdate,
    service: TaxonomyService = Depends(get_taxonomy_service),
    current_user: TeacherUser = None,
    db: Session = Depends(get_db)
):
    """Update grade"""
    data = {k: v for k, v in request.model_dump().items() if v is not None}
    user_id = None
    if current_user and current_user.role and current_user.role.value != "admin":
        user_id = current_user.id
    grade = service.update_grade(grade_id, data, user_id=user_id)
    if not grade:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Grade not found"
        )
    db.commit()
    db.refresh(grade)
    return grade


@router.delete("/grades/{grade_id}")
async def delete_grade(
    grade_id: str,
    service: TaxonomyService = Depends(get_taxonomy_service),
    current_user: TeacherUser = None,
    db: Session = Depends(get_db)
):
    """Delete grade"""
    user_id = None
    if current_user and current_user.role and current_user.role.value != "admin":
        user_id = current_user.id
    if user_id:
        grade = service.get_grade_by_id(grade_id)
        if not grade or grade.usersid != user_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Grade not found"
            )
    if service.grade_has_topics(grade_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Khối lớp đang có chủ đề, không thể xóa"
        )
    deleted = service.delete_grade(grade_id, user_id=user_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Grade not found"
        )
    db.commit()
    return {"message": "Grade deleted"}


@router.get("/topics", response_model=List[TopicResponse])
async def get_topics(
    subject_id: Optional[str] = Query(None),
    service: TaxonomyService = Depends(get_taxonomy_service),
    current_user: TeacherUser = None
):
    """Get all topics, optionally filtered by subject"""
    user_id = None
    if current_user and current_user.role and current_user.role.value != "admin":
        user_id = current_user.id
    return service.get_all_topics(subject_id, user_id=user_id)


@router.post("/topics", response_model=TopicResponse, status_code=status.HTTP_201_CREATED)
async def create_topic(
    request: TopicCreate,
    service: TaxonomyService = Depends(get_taxonomy_service),
    current_user: TeacherUser = None,
    db: Session = Depends(get_db)
):
    """Create topic"""
    data = request.model_dump()
    if not data.get("id"):
        data["id"] = generate_uuid()
    if current_user and current_user.role and current_user.role.value != "admin":
        subject = service.get_subject_by_id(data["subject_id"])
        if not subject or subject.usersid != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Bạn không có quyền tạo chủ đề cho môn học này"
            )
    topic = service.create_topic(data)
    db.commit()
    db.refresh(topic)
    return topic


@router.put("/topics/{topic_id}", response_model=TopicResponse)
async def update_topic(
    topic_id: str,
    request: TopicUpdate,
    service: TaxonomyService = Depends(get_taxonomy_service),
    current_user: TeacherUser = None,
    db: Session = Depends(get_db)
):
    """Update topic"""
    data = {k: v for k, v in request.model_dump().items() if v is not None}
    user_id = None
    if current_user and current_user.role and current_user.role.value != "admin":
        user_id = current_user.id
    topic = service.update_topic(topic_id, data, user_id=user_id)
    if not topic:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Topic not found"
        )
    db.commit()
    db.refresh(topic)
    return topic


@router.delete("/topics/{topic_id}")
async def delete_topic(
    topic_id: str,
    service: TaxonomyService = Depends(get_taxonomy_service),
    current_user: TeacherUser = None,
    db: Session = Depends(get_db)
):
    """Soft delete topic"""
    user_id = None
    if current_user and current_user.role and current_user.role.value != "admin":
        user_id = current_user.id
    deleted = service.delete_topic(topic_id, user_id=user_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Topic not found"
        )
    db.commit()
    return {"message": "Topic deleted"}
