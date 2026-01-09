"""
Authentication Service - Business Logic for Auth Operations
"""
from datetime import datetime, timedelta
from typing import Optional, Tuple
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models import User, RefreshToken, PasswordResetToken
from app.models.shared.base import generate_uuid
from app.utils.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token
)


class AuthService:
    """Service for authentication operations"""

    def __init__(self, db: Session):
        self.db = db

    def register_user(self, email: str, name: str, password: str, role: str = "teacher") -> User:
        """Register a new user"""
        # Check if user exists
        existing_user = self.db.query(User).filter(User.email == email).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )

        # Create new user
        user = User(
            id=generate_uuid(),
            email=email,
            name=name,
            password=get_password_hash(password),
            role=role
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def login_user(self, email: str, password: str) -> Tuple[str, str, User]:
        """
        Authenticate user and return tokens
        Returns: (access_token, refresh_token, user)
        """
        user = self.db.query(User).filter(User.email == email).first()
        if not user or not user.password or not verify_password(password, user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password"
            )

        # Create tokens
        access_token = create_access_token(data={"sub": user.id})
        refresh_token_str = create_refresh_token(data={"sub": user.id})

        # Save refresh token
        refresh_token = RefreshToken(
            id=generate_uuid(),
            user_id=user.id,
            token=refresh_token_str,
            expires_at=datetime.utcnow() + timedelta(days=7)
        )
        self.db.add(refresh_token)
        self.db.commit()

        return access_token, refresh_token_str, user

    def refresh_access_token(self, refresh_token_str: str) -> str:
        """Generate new access token from refresh token"""
        token = self.db.query(RefreshToken).filter(
            RefreshToken.token == refresh_token_str,
            RefreshToken.revoked == False,
            RefreshToken.expires_at > datetime.utcnow()
        ).first()

        if not token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired refresh token"
            )

        access_token = create_access_token(data={"sub": token.user_id})
        return access_token

    def logout_user(self, refresh_token_str: str) -> None:
        """Revoke refresh token"""
        token = self.db.query(RefreshToken).filter(
            RefreshToken.token == refresh_token_str
        ).first()

        if token:
            token.revoked = True
            self.db.commit()

    def request_password_reset(self, email: str) -> str:
        """Create password reset token"""
        user = self.db.query(User).filter(User.email == email).first()
        if not user:
            # Don't reveal if email exists
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="If this email exists, a reset link will be sent"
            )

        # Create reset token
        reset_token = PasswordResetToken(
            id=generate_uuid(),
            user_id=user.id,
            token=generate_uuid(),
            expires_at=datetime.utcnow() + timedelta(hours=24)
        )
        self.db.add(reset_token)
        self.db.commit()

        return reset_token.token

    def reset_password(self, token: str, new_password: str) -> None:
        """Reset password using reset token"""
        reset_token = self.db.query(PasswordResetToken).filter(
            PasswordResetToken.token == token,
            PasswordResetToken.used_at == None,
            PasswordResetToken.expires_at > datetime.utcnow()
        ).first()

        if not reset_token:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired reset token"
            )

        # Update password
        user = self.db.query(User).filter(User.id == reset_token.user_id).first()
        user.password = get_password_hash(new_password)
        reset_token.used_at = datetime.utcnow()

        self.db.commit()
