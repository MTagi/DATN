"""
Auth Router
Handles authentication endpoints (login, register, refresh token, etc.)
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import select
import uuid as uuid_lib
from pathlib import Path

from app.database import get_db
from app.utils.storage.minio_client import upload_bytes
from app.schemas.auth.auth import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    GoogleAuthRequest,
    RefreshTokenRequest,
    UpdateProfileRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest
)
from app.schemas.auth.user import UserResponse
from app.services.auth.user_service import UserService
from app.utils.security.password import hash_password, verify_password
from app.utils.security.jwt import create_access_token, create_refresh_token, decode_refresh_token
from app.models import User, UserRole, Role
from app.dependencies import get_current_user, CurrentUser
from app.utils.config.settings import get_settings
import uuid
from urllib.parse import urlencode

router = APIRouter(prefix="/auth", tags=["Authentication"])
settings = get_settings()


def _resolve_role_id(db: Session, role_name: str | None) -> int | None:
    if not role_name:
        return None
    role = db.execute(select(Role).where(Role.role_name == role_name)).scalar_one_or_none()
    if not role:
        role = Role(role_name=role_name)
        db.add(role)
        db.flush()
    return role.id


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(request: RegisterRequest, db: Session = Depends(get_db)):
    """Register new user"""
    user_service = UserService(db)

    # Check if user exists
    existing_user = user_service.get_by_email(request.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Create user
    hashed_password = hash_password(request.password)
    role_raw = (request.role or "").strip().lower()
    if not role_raw:
        role_value = UserRole.TEACHER.value
    else:
        try:
            role_value = UserRole(role_raw).value
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid role"
            )

    user_data = {
        "id": str(uuid.uuid4()),
        "email": request.email,
        "name": request.name,
        "school": request.school,
        "password": hashed_password,
        "role": role_value,
        "rolesid": _resolve_role_id(db, role_value),
        "description": request.description
    }
    user = user_service.create(user_data)
    db.commit()

    # Generate tokens
    access_token = create_access_token({"sub": user.id})
    refresh_token = create_refresh_token({"sub": user.id})

    # Convert user to UserResponse
    user_response = UserResponse.model_validate(user)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user=user_response
    )


@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    """Login user"""
    user_service = UserService(db)

    # Find user
    user = user_service.get_by_email(request.email)
    if not user or not user.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    # Verify password
    if not verify_password(request.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    if user.role is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản bạn đã bị vô hiệu hóa"
        )

    # Generate tokens
    access_token = create_access_token({"sub": user.id})
    refresh_token = create_refresh_token({"sub": user.id})

    # Convert user to UserResponse
    user_response = UserResponse.model_validate(user)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user=user_response
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(request: RefreshTokenRequest, db: Session = Depends(get_db)):
    """Refresh access token"""
    payload = decode_refresh_token(request.refresh_token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload"
        )

    # Get user from database
    user_service = UserService(db)
    user = user_service.get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Generate new tokens
    access_token = create_access_token({"sub": user_id})
    refresh_token = create_refresh_token({"sub": user_id})

    # Convert user to UserResponse
    user_response = UserResponse.model_validate(user)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user=user_response
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: CurrentUser):
    """Get current user information"""
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_profile(
    request: UpdateProfileRequest,
    current_user: CurrentUser,
    db: Session = Depends(get_db)
):
    """Update current user profile"""
    user_service = UserService(db)
    import sys; print(f"DEBUG update_profile: request.role={getattr(request, 'role', 'NO_ROLE_ATTR')!r}", file=sys.stderr, flush=True)

    # Prepare update data
    update_data = {}

    # Update basic fields if provided
    if request.name is not None:
        update_data["name"] = request.name
    if request.school is not None:
        update_data["school"] = request.school
    if request.description is not None:
        update_data["description"] = request.description
    if request.avatar is not None:
        update_data["avatar_url"] = request.avatar
    if request.role is not None:
        try:
            role_value = UserRole(request.role.lower()).value
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid role"
            )
        update_data["role"] = role_value
        update_data["rolesid"] = _resolve_role_id(db, role_value)

    # Handle password change
    if request.current_password and request.new_password:
        # Verify current password
        if not current_user.password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Tài khoản Google OAuth không thể đổi mật khẩu"
            )

        if not verify_password(request.current_password, current_user.password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Mật khẩu hiện tại không đúng"
            )

        # Hash and update new password
        update_data["password"] = hash_password(request.new_password)

    # Check if there's anything to update
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Không có thông tin nào để cập nhật"
        )

    # Update user
    updated_user = user_service.update(current_user.id, update_data)
    db.commit()
    db.refresh(updated_user)

    return updated_user


@router.post("/upload-avatar")
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: CurrentUser = ...
):
    """Upload avatar image to MinIO"""
    # Validate file type
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Chỉ chấp nhận file ảnh (image/*)"
        )

    # Validate file size (max 5MB)
    contents = await file.read()
    if len(contents) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Kích thước file tối đa 5MB"
        )

    # Generate unique filename
    file_ext = Path(file.filename).suffix if file.filename else ".jpg"
    object_name = f"avatars/{current_user.id}/{uuid_lib.uuid4()}{file_ext}"

    try:
        # Upload to MinIO
        public_url = upload_bytes(
            data=contents,
            object_name=object_name,
            content_type=file.content_type
        )

        return {
            "url": public_url,
            "message": "Upload ảnh thành công"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Lỗi khi upload file: {str(e)}"
        )


@router.get("/google")
async def google_auth():
    """
    Initiate Google OAuth flow
    Returns the Google OAuth authorization URL
    """
    if not settings.google_client_id or not settings.google_redirect_uri:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Google OAuth not configured"
        )

    # Build Google OAuth URL
    params = {
        "client_id": settings.google_client_id,
        "redirect_uri": settings.google_redirect_uri,
        "response_type": "code",
        "scope": "openid email profile",
        "access_type": "offline",
        "prompt": "consent"
    }

    auth_url = f"https://accounts.google.com/o/oauth2/v2/auth?{urlencode(params)}"

    return {"auth_url": auth_url}


@router.get("/google/callback")
async def google_callback(code: str, db: Session = Depends(get_db)):
    """
    Handle Google OAuth callback
    Exchange authorization code for user tokens
    """
    import httpx

    try:
        # 1. Exchange code for tokens
        token_url = "https://oauth2.googleapis.com/token"
        token_data = {
            "code": code,
            "client_id": settings.google_client_id,
            "client_secret": settings.google_client_secret,
            "redirect_uri": settings.google_redirect_uri,
            "grant_type": "authorization_code"
        }

        async with httpx.AsyncClient() as client:
            token_response = await client.post(token_url, data=token_data)

            if token_response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Failed to exchange code for tokens"
                )

            tokens = token_response.json()

            # 2. Get user info
            userinfo_url = "https://www.googleapis.com/oauth2/v2/userinfo"
            userinfo_response = await client.get(
                userinfo_url,
                headers={"Authorization": f"Bearer {tokens['access_token']}"}
            )

            if userinfo_response.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Failed to get user info from Google"
                )

            userinfo = userinfo_response.json()

        # 3. Create or get user
        user_service = UserService(db)
        user = user_service.get_by_email(userinfo["email"])

        if not user:
            # Create new user
            role_value = UserRole.TEACHER.value
            user_data = {
                "id": str(uuid.uuid4()),
                "email": userinfo["email"],
                "name": userinfo.get("name", userinfo["email"]),
                "avatar_url": userinfo.get("picture"),
                "role": role_value,
                "rolesid": _resolve_role_id(db, role_value),
                "password": None  # Google OAuth users don't have password
            }
            user = user_service.create(user_data)
            db.commit()
        elif user.role is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Tài khoản bạn đã bị vô hiệu hóa"
            )

        # 4. Generate JWT tokens
        access_token = create_access_token({"sub": user.id})
        refresh_token = create_refresh_token({"sub": user.id})

        # Convert user to UserResponse
        user_response = UserResponse.model_validate(user)

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            user=user_response
        )

    except httpx.HTTPError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"HTTP error occurred: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred: {str(e)}"
        )


@router.post("/forgot-password")
async def forgot_password(
    request: ForgotPasswordRequest,
    db: Session = Depends(get_db)
):
    """
    Request password reset
    Returns a reset token (in production, this would be sent via email)
    """
    from app.services.auth.password_reset_token_service import PasswordResetTokenService
    from app.models import PasswordResetToken
    from datetime import datetime, timedelta
    import secrets

    user_service = UserService(db)
    reset_service = PasswordResetTokenService(db)

    # Check if user exists
    user = user_service.get_by_email(request.email)
    if not user:
        # Don't reveal if email exists or not (security best practice)
        return {
            "message": "Nếu email tồn tại trong hệ thống, bạn sẽ nhận được link reset mật khẩu"
        }

    # Generate reset token
    reset_token = secrets.token_urlsafe(32)
    expires_at = datetime.utcnow() + timedelta(hours=1)  # Token expires in 1 hour

    # Create reset token record
    token_data = {
        "id": str(uuid.uuid4()),
        "user_id": user.id,
        "token": reset_token,
        "expires_at": expires_at
    }
    reset_service.create(token_data)
    db.commit()

    # In production, send email with reset link
    # For now, return the token directly
    return {
        "message": "Mã reset mật khẩu đã được tạo",
        "reset_token": reset_token,  # Remove this in production
        "expires_at": expires_at.isoformat(),
        "note": "Trong môi trường production, token sẽ được gửi qua email"
    }


@router.post("/reset-password")
async def reset_password(
    request: ResetPasswordRequest,
    db: Session = Depends(get_db)
):
    """
    Reset password using reset token
    """
    from app.services.auth.password_reset_token_service import PasswordResetTokenService

    user_service = UserService(db)
    reset_service = PasswordResetTokenService(db)

    # Validate token
    token_obj = reset_service.get_valid_token(request.token)
    if not token_obj:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Token không hợp lệ hoặc đã hết hạn"
        )

    # Get user
    user = user_service.get_by_id(token_obj.user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Người dùng không tồn tại"
        )

    # Update password
    hashed_password = hash_password(request.new_password)
    user_service.update(user.id, {"password": hashed_password})

    # Mark token as used
    reset_service.mark_as_used(request.token)

    db.commit()

    return {
        "message": "Đặt lại mật khẩu thành công"
    }
