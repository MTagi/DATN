from __future__ import annotations

from typing import Iterable, Callable

from fastapi import Depends, HTTPException, status

from app.dependencies import get_current_user
from app.models import User, UserRole


def require_role(roles: Iterable[UserRole]) -> Callable[[User], User]:
    """
    Generic role-based dependency for FastAPI routes.

    Example:
        @router.get("/teacher-only")
        def handler(current_user=Depends(require_role([UserRole.TEACHER]))):
            ...
    """

    def dependency(current_user: User = Depends(get_current_user)) -> User:
        allowed = {role.value if hasattr(role, "value") else str(role) for role in roles}
        current_role_value = current_user.role.value if hasattr(current_user.role, "value") else str(current_user.role)
        if current_role_value not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Không đủ quyền truy cập tài nguyên này",
            )
        return current_user

    return dependency


def require_teacher(current_user: User = Depends(get_current_user)) -> User:
    return require_role([UserRole.TEACHER])(current_user)  # type: ignore[arg-type]


def require_student(current_user: User = Depends(get_current_user)) -> User:
    return require_role([UserRole.STUDENT])(current_user)  # type: ignore[arg-type]


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    return require_role([UserRole.ADMIN])(current_user)  # type: ignore[arg-type]


def require_teacher_or_student(current_user: User = Depends(get_current_user)) -> User:
    return require_role([UserRole.TEACHER, UserRole.STUDENT])(current_user)  # type: ignore[arg-type]
