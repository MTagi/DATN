"""
Admin Router
Handles admin dashboard and user management endpoints
"""
import logging
from fastapi import APIRouter, Depends, Query, HTTPException, status
from typing import List, Optional

from app.dependencies import AdminUser, DBSession
from app.services.admin.admin_stats_service import AdminStatsService
from app.services.admin.admin_user_service import AdminUserService
from app.schemas.admin.admin import (
    AdminDashboardResponse,
    UserStatistics,
    QuestionStatistics,
    ExamStatistics,
    DocumentStatistics,
    SystemHealthStatistics,
    TopTeacher,
    AdminUserCreate,
    AdminUserUpdate,
    AdminUserResponse,
    AdminUserListResponse,
    AdminResetPasswordRequest,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/admin", tags=["Admin"])


# ==================== Dashboard & Statistics ====================

@router.get("/dashboard", response_model=AdminDashboardResponse)
async def get_dashboard(
    db: DBSession,
    current_user: AdminUser
):
    """
    Lấy toàn bộ dữ liệu dashboard admin.
    Bao gồm: thống kê users, questions, exams, documents, AI usage, system health.
    """
    stats_service = AdminStatsService(db)
    return stats_service.get_dashboard()


@router.get("/stats/users", response_model=UserStatistics)
async def get_user_statistics(
    db: DBSession,
    current_user: AdminUser
):
    """Thống kê người dùng"""
    stats_service = AdminStatsService(db)
    return stats_service.get_user_statistics()


@router.get("/stats/questions", response_model=QuestionStatistics)
async def get_question_statistics(
    db: DBSession,
    current_user: AdminUser
):
    """Thống kê ngân hàng câu hỏi"""
    stats_service = AdminStatsService(db)
    return stats_service.get_question_statistics()


@router.get("/stats/exams", response_model=ExamStatistics)
async def get_exam_statistics(
    db: DBSession,
    current_user: AdminUser
):
    """Thống kê đề thi"""
    stats_service = AdminStatsService(db)
    return stats_service.get_exam_statistics()


@router.get("/stats/documents", response_model=DocumentStatistics)
async def get_document_statistics(
    db: DBSession,
    current_user: AdminUser
):
    """Thống kê tài liệu và GraphRAG"""
    stats_service = AdminStatsService(db)
    return stats_service.get_document_statistics()


@router.get("/stats/system-health", response_model=SystemHealthStatistics)
async def get_system_health(
    db: DBSession,
    current_user: AdminUser
):
    """Kiểm tra sức khỏe hệ thống"""
    stats_service = AdminStatsService(db)
    return stats_service.get_system_health()


@router.get("/stats/top-teachers", response_model=List[TopTeacher])
async def get_top_teachers(
    db: DBSession,
    current_user: AdminUser,
    limit: int = Query(10, ge=1, le=50)
):
    """Danh sách giáo viên tích cực nhất"""
    stats_service = AdminStatsService(db)
    return stats_service.get_top_teachers(limit=limit)


# ==================== User Management ====================

@router.get("/users", response_model=AdminUserListResponse)
async def list_users(
    db: DBSession,
    current_user: AdminUser,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None, description="Tìm theo email hoặc tên"),
    role: Optional[str] = Query(None, description="Lọc theo role: teacher, admin"),
    is_active: Optional[bool] = Query(None, description="Lọc theo trạng thái"),
    sort_by: str = Query("created_at", description="Sắp xếp theo: created_at, email, full_name"),
    sort_order: str = Query("desc", description="Thứ tự: asc, desc")
):
    """
    Danh sách người dùng với phân trang và bộ lọc.
    Mỗi user kèm theo thống kê số câu hỏi, đề thi, thư viện tài liệu.
    """
    user_service = AdminUserService(db)
    return user_service.get_users(
        page=page,
        page_size=page_size,
        search=search,
        role=role,
        is_active=is_active,
        sort_by=sort_by,
        sort_order=sort_order
    )


@router.get("/users/{user_id}", response_model=AdminUserResponse)
async def get_user(
    user_id: str,
    db: DBSession,
    current_user: AdminUser
):
    """Chi tiết người dùng"""
    user_service = AdminUserService(db)
    user = user_service.get_user_by_id(user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy người dùng"
        )

    return user


@router.post("/users", response_model=AdminUserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    request: AdminUserCreate,
    db: DBSession,
    current_user: AdminUser
):
    """Tạo người dùng mới"""
    user_service = AdminUserService(db)
    user, error = user_service.create_user(request)

    if error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    db.commit()
    return user


@router.put("/users/{user_id}", response_model=AdminUserResponse)
async def update_user(
    user_id: str,
    request: AdminUserUpdate,
    db: DBSession,
    current_user: AdminUser
):
    """Cập nhật thông tin người dùng"""
    # Prevent admin from demoting themselves
    if user_id == current_user.id and request.role and request.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Không thể thay đổi role của chính mình"
        )

    user_service = AdminUserService(db)
    user, error = user_service.update_user(user_id, request)

    if error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    db.commit()
    return user


@router.post("/users/{user_id}/reset-password")
async def reset_user_password(
    user_id: str,
    request: AdminResetPasswordRequest,
    db: DBSession,
    current_user: AdminUser
):
    """Reset mật khẩu người dùng"""
    user_service = AdminUserService(db)
    success, error = user_service.reset_password(user_id, request.new_password)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    db.commit()
    return {"message": "Đã reset mật khẩu thành công"}


@router.post("/users/{user_id}/activate")
async def activate_user(
    user_id: str,
    db: DBSession,
    current_user: AdminUser
):
    """Kích hoạt người dùng đã bị vô hiệu hóa"""
    user_service = AdminUserService(db)
    success, error = user_service.activate_user(user_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    db.commit()
    return {"message": "Đã kích hoạt người dùng"}


@router.post("/users/{user_id}/deactivate")
async def deactivate_user(
    user_id: str,
    db: DBSession,
    current_user: AdminUser
):
    """Vô hiệu hóa người dùng (soft delete)"""
    # Prevent admin from deactivating themselves
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Không thể vô hiệu hóa chính mình"
        )

    user_service = AdminUserService(db)
    success, error = user_service.delete_user(user_id, hard_delete=False)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    db.commit()
    return {"message": "Đã vô hiệu hóa người dùng"}


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: str,
    db: DBSession,
    current_user: AdminUser,
    hard: bool = Query(False, description="Xóa vĩnh viễn (không thể khôi phục)")
):
    """
    Xóa người dùng.
    - Mặc định: soft delete (vô hiệu hóa)
    - hard=true: xóa vĩnh viễn khỏi database
    """
    # Prevent admin from deleting themselves
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Không thể xóa chính mình"
        )

    user_service = AdminUserService(db)
    success, error = user_service.delete_user(user_id, hard_delete=hard)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error
        )

    db.commit()

    if hard:
        return {"message": "Đã xóa vĩnh viễn người dùng"}
    return {"message": "Đã vô hiệu hóa người dùng"}


@router.post("/users/bulk-activate")
async def bulk_activate_users(
    user_ids: List[str],
    db: DBSession,
    current_user: AdminUser
):
    """Kích hoạt nhiều người dùng cùng lúc"""
    if not user_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Danh sách user IDs không được rỗng"
        )

    user_service = AdminUserService(db)
    count = user_service.bulk_update_status(user_ids, is_active=True)
    db.commit()

    return {"message": f"Đã kích hoạt {count} người dùng", "updated_count": count}


@router.post("/users/bulk-deactivate")
async def bulk_deactivate_users(
    user_ids: List[str],
    db: DBSession,
    current_user: AdminUser
):
    """Vô hiệu hóa nhiều người dùng cùng lúc"""
    if not user_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Danh sách user IDs không được rỗng"
        )

    # Filter out current user
    user_ids = [uid for uid in user_ids if uid != current_user.id]

    user_service = AdminUserService(db)
    count = user_service.bulk_update_status(user_ids, is_active=False)
    db.commit()

    return {"message": f"Đã vô hiệu hóa {count} người dùng", "updated_count": count}


@router.get("/users/{user_id}/activity")
async def get_user_activity(
    user_id: str,
    db: DBSession,
    current_user: AdminUser,
    limit: int = Query(50, ge=1, le=200)
):
    """Xem hoạt động gần đây của người dùng"""
    user_service = AdminUserService(db)

    # Check user exists
    user = user_service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy người dùng"
        )

    activities = user_service.get_user_activity(user_id, limit=limit)
    return {"user_id": user_id, "activities": activities}
