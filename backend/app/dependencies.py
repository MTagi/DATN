"""
Dependency Injection Container - Simplified
Provides dependencies for controllers and services
Only imports services that use new models
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import Annotated

from app.database import get_db
from app.utils.security.jwt import decode_access_token

# Import only services that work with new models
try:
    from app.services.auth.user_service import UserService
    from app.services.questions.question_service import QuestionService
    from app.services.taxonomy.subject_service import SubjectService
    from app.services.taxonomy.grade_service import GradeService
    from app.services.taxonomy.topic_service import TopicService

    # Controllers have been removed - routers now use services directly
except ImportError as e:
    print(f"Warning: Could not import some services: {e}")

from app.models.auth.user import User

# Security
security = HTTPBearer()


# ============ Service Dependencies ============
# Note: Only essential services are loaded
# Other services/controllers are defined directly in routers

def get_user_service(db: Session = Depends(get_db)) -> UserService:
    return UserService(db)


def get_question_service(db: Session = Depends(get_db)) -> QuestionService:
    return QuestionService(db)


def get_subject_service(db: Session = Depends(get_db)) -> SubjectService:
    return SubjectService(db)


def get_grade_service(db: Session = Depends(get_db)) -> GradeService:
    return GradeService(db)


def get_topic_service(db: Session = Depends(get_db)) -> TopicService:
    return TopicService(db)


# ============ Controller Dependencies ============
# Controllers removed - routers now use services directly


# ============ Auth Dependencies ============

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Get current authenticated user"""
    token = credentials.credentials
    payload = decode_access_token(token)

    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload"
        )

    # Use Session directly to query User model
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return user


async def require_teacher(current_user: User = Depends(get_current_user)) -> User:
    """Require teacher role"""
    if not current_user.role or current_user.role.value not in ["teacher", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Teacher or admin access required"
        )
    return current_user


async def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Require admin role"""
    if not current_user.role or current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user


# Type annotations for cleaner usage
CurrentUser = Annotated[User, Depends(get_current_user)]
TeacherUser = Annotated[User, Depends(require_teacher)]
AdminUser = Annotated[User, Depends(require_admin)]
DBSession = Annotated[Session, Depends(get_db)]
