"""
Admin User Management Service
CRUD operations for user management by admin
"""
import logging
from datetime import datetime
from typing import List, Optional, Dict, Any, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import select, func, or_

from app.models import User, Role, Question, Exam, DocumentLibrary
from app.models.shared.base import generate_uuid
from app.utils.security.password import hash_password
from app.schemas.admin.admin import (
    AdminUserResponse,
    AdminUserListResponse,
    AdminUserCreate,
    AdminUserUpdate
)

logger = logging.getLogger(__name__)


class AdminUserService:
    """Service for admin user management"""

    def __init__(self, db: Session):
        self.db = db

    def get_users(
        self,
        page: int = 1,
        page_size: int = 20,
        search: Optional[str] = None,
        role: Optional[str] = None,
        is_active: Optional[bool] = None,
        sort_by: str = "created_at",
        sort_order: str = "desc"
    ) -> AdminUserListResponse:
        """Get paginated list of users with filters"""
        try:
            # Base query
            query = select(User)

            # Apply filters
            if search:
                search_pattern = f"%{search}%"
                query = query.where(
                    or_(
                        User.email.ilike(search_pattern),
                        User.name.ilike(search_pattern)
                    )
                )

            if role:
                query = query.where(User.role == role)

            if is_active is not None:
                query = query.where(User.role.isnot(None) if is_active else User.role.is_(None))

            # Get total count
            count_query = select(func.count()).select_from(query.subquery())
            total = self.db.execute(count_query).scalar() or 0

            # Apply sorting
            sort_column = {
                "created_at": User.created_at,
                "email": User.email,
                "full_name": User.name,
                "name": User.name,
            }.get(sort_by, User.created_at)
            if sort_order == "desc":
                query = query.order_by(sort_column.desc())
            else:
                query = query.order_by(sort_column.asc())

            # Apply pagination
            offset = (page - 1) * page_size
            query = query.offset(offset).limit(page_size)

            # Execute query
            users = self.db.execute(query).scalars().all()

            # Get statistics for each user
            user_responses = []
            for user in users:
                user_response = self._build_user_response(user)
                user_responses.append(user_response)

            total_pages = (total + page_size - 1) // page_size

            return AdminUserListResponse(
                users=user_responses,
                total=total,
                page=page,
                page_size=page_size,
                total_pages=total_pages
            )

        except Exception as e:
            logger.error(f"Error getting users: {e}")
            return AdminUserListResponse(
                users=[], total=0, page=page, page_size=page_size, total_pages=0
            )

    def get_user_by_id(self, user_id: str) -> Optional[AdminUserResponse]:
        """Get user by ID with statistics"""
        try:
            user = self.db.get(User, user_id)
            if not user:
                return None
            return self._build_user_response(user)
        except Exception as e:
            logger.error(f"Error getting user {user_id}: {e}")
            return None

    def create_user(self, data: AdminUserCreate) -> Tuple[Optional[AdminUserResponse], Optional[str]]:
        """Create new user"""
        try:
            # Check if email exists
            existing = self.db.execute(
                select(User).where(User.email == data.email)
            ).scalar_one_or_none()

            if existing:
                return None, "Email đã tồn tại trong hệ thống"

            # Create user
            role_value = data.role or "teacher"
            user = User(
                id=generate_uuid(),
                email=data.email,
                password=hash_password(data.password),
                name=data.full_name,
                role=role_value,
                rolesid=self._resolve_role_id(role_value),
                created_at=datetime.utcnow(),
            )

            self.db.add(user)
            self.db.flush()

            return self._build_user_response(user), None

        except Exception as e:
            logger.error(f"Error creating user: {e}")
            return None, str(e)

    def update_user(self, user_id: str, data: AdminUserUpdate) -> Tuple[Optional[AdminUserResponse], Optional[str]]:
        """Update user"""
        try:
            user = self.db.get(User, user_id)
            if not user:
                return None, "Không tìm thấy người dùng"

            # Check email uniqueness if changing
            if data.email and data.email != user.email:
                existing = self.db.execute(
                    select(User).where(User.email == data.email)
                ).scalar_one_or_none()

                if existing:
                    return None, "Email đã tồn tại trong hệ thống"
                user.email = data.email

            if data.full_name is not None:
                user.name = data.full_name

            if data.role is not None:
                role_value = data.role
                user.role = role_value
                user.rolesid = self._resolve_role_id(role_value)

            if data.is_active is not None:
                if data.is_active:
                    self._activate_user(user, role_override=data.role)
                else:
                    self._deactivate_user(user)

            self.db.flush()

            return self._build_user_response(user), None

        except Exception as e:
            logger.error(f"Error updating user {user_id}: {e}")
            return None, str(e)

    def reset_password(self, user_id: str, new_password: str) -> Tuple[bool, Optional[str]]:
        """Reset user password"""
        try:
            user = self.db.get(User, user_id)
            if not user:
                return False, "Không tìm thấy người dùng"

            user.password = hash_password(new_password)
            self.db.flush()

            return True, None

        except Exception as e:
            logger.error(f"Error resetting password for {user_id}: {e}")
            return False, str(e)

    def delete_user(self, user_id: str, hard_delete: bool = False) -> Tuple[bool, Optional[str]]:
        """Delete user (soft or hard)"""
        try:
            user = self.db.get(User, user_id)
            if not user:
                return False, "Không tìm thấy người dùng"

            if hard_delete:
                # Hard delete - remove from database
                self.db.delete(user)
            else:
                # Soft delete - deactivate
                self._deactivate_user(user)

            self.db.flush()
            return True, None

        except Exception as e:
            logger.error(f"Error deleting user {user_id}: {e}")
            return False, str(e)

    def activate_user(self, user_id: str) -> Tuple[bool, Optional[str]]:
        """Activate a deactivated user"""
        try:
            user = self.db.get(User, user_id)
            if not user:
                return False, "Không tìm thấy người dùng"

            self._activate_user(user)
            self.db.flush()

            return True, None

        except Exception as e:
            logger.error(f"Error activating user {user_id}: {e}")
            return False, str(e)

    def bulk_update_status(self, user_ids: List[str], is_active: bool) -> int:
        """Bulk update user status"""
        try:
            count = 0
            for user_id in user_ids:
                user = self.db.get(User, user_id)
                if user:
                    if is_active:
                        self._activate_user(user)
                    else:
                        self._deactivate_user(user)
                    count += 1

            self.db.flush()
            return count

        except Exception as e:
            logger.error(f"Error bulk updating users: {e}")
            return 0

    def _build_user_response(self, user: User) -> AdminUserResponse:
        """Build user response with statistics"""
        # Get question count
        question_count = self.db.execute(
            select(func.count(Question.id))
            .where(Question.created_by == user.id)
            .where(Question.is_deleted == False)
        ).scalar() or 0

        # Get exam count
        exam_count = self.db.execute(
            select(func.count(Exam.id))
            .where(Exam.teacher_id == user.id)
        ).scalar() or 0

        # Get library count
        library_count = self.db.execute(
            select(func.count(DocumentLibrary.id))
            .where(DocumentLibrary.teacher_id == user.id)
        ).scalar() or 0

        return AdminUserResponse(
            id=user.id,
            email=user.email,
            full_name=user.name,
            role=self._get_role_name(user),
            is_active=user.role is not None,
            created_at=user.created_at,
            last_login=None,  # Would need to track this separately
            question_count=question_count,
            exam_count=exam_count,
            library_count=library_count
        )

    def get_user_activity(self, user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent activity for a user"""
        activities = []

        try:
            # Get recent questions
            questions = self.db.execute(
                select(Question)
                .where(Question.created_by == user_id)
                .order_by(Question.created_at.desc())
                .limit(limit // 2)
            ).scalars().all()

            for q in questions:
                activities.append({
                    "type": "question",
                    "action": "created",
                    "resource_id": q.id,
                    "resource": q.content[:100] + "..." if len(q.content) > 100 else q.content,
                    "created_at": q.created_at
                })

            # Get recent exams
            exams = self.db.execute(
                select(Exam)
                .where(Exam.teacher_id == user_id)
                .order_by(Exam.created_at.desc())
                .limit(limit // 2)
            ).scalars().all()

            for e in exams:
                activities.append({
                    "type": "exam",
                    "action": "created",
                    "resource_id": e.id,
                    "resource": e.title,
                    "created_at": e.created_at
                })

            # Sort by date
            activities.sort(key=lambda x: x["created_at"], reverse=True)

            return activities[:limit]

        except Exception as e:
            logger.error(f"Error getting user activity: {e}")
            return []

    def _resolve_role_id(self, role_name: Optional[str]) -> Optional[int]:
        if not role_name:
            return None
        role = self.db.execute(
            select(Role).where(Role.role_name == role_name)
        ).scalar_one_or_none()
        if not role:
            role = Role(role_name=role_name)
            self.db.add(role)
            self.db.flush()
        return role.id

    def _get_role_name(self, user: User) -> str:
        if user.role:
            return user.role.value if hasattr(user.role, "value") else str(user.role)
        if user.rolesid:
            role = self.db.get(Role, user.rolesid)
            if role and role.role_name:
                return role.role_name
        return "teacher"

    def _activate_user(self, user: User, role_override: Optional[str] = None) -> None:
        role_name = role_override or self._get_role_name_from_id(user.rolesid) or "teacher"
        user.role = role_name
        user.rolesid = self._resolve_role_id(role_name)

    def _deactivate_user(self, user: User) -> None:
        current_role = user.role.value if hasattr(user.role, "value") else user.role
        if current_role and not user.rolesid:
            user.rolesid = self._resolve_role_id(current_role)
        user.role = None

    def _get_role_name_from_id(self, role_id: Optional[int]) -> Optional[str]:
        if not role_id:
            return None
        role = self.db.get(Role, role_id)
        return role.role_name if role else None
