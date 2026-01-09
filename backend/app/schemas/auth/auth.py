"""Auth Schemas"""
from pydantic import BaseModel, EmailStr, field_validator, model_validator
from typing import Optional
from app.schemas.auth.user import UserResponse

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class RegisterRequest(BaseModel):
    name: str
    school: Optional[str] = None
    description: Optional[str] = None
    email: EmailStr
    password: str
    confirm_password: str
    role: Optional[str] = None

    @model_validator(mode='after')
    def check_passwords_match(self):
        """Kiểm tra password và confirm_password phải khớp nhau"""
        if self.password != self.confirm_password:
            raise ValueError('Mật khẩu và xác nhận mật khẩu không khớp')
        return self

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse

class GoogleAuthRequest(BaseModel):
    token: str

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class UpdateProfileRequest(BaseModel):
    name: Optional[str] = None
    school: Optional[str] = None
    description: Optional[str] = None
    avatar: Optional[str] = None
    role: Optional[str] = None
    current_password: Optional[str] = None
    new_password: Optional[str] = None

    @model_validator(mode='after')
    def check_password_fields(self):
        """Nếu muốn đổi password, phải cung cấp cả current_password và new_password"""
        if self.current_password and not self.new_password:
            raise ValueError('Phải cung cấp mật khẩu mới khi muốn đổi mật khẩu')
        if self.new_password and not self.current_password:
            raise ValueError('Phải cung cấp mật khẩu hiện tại để đổi mật khẩu')
        return self


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str
    confirm_password: str

    @model_validator(mode='after')
    def check_passwords_match(self):
        """Kiểm tra password và confirm_password phải khớp nhau"""
        if self.new_password != self.confirm_password:
            raise ValueError('Mật khẩu và xác nhận mật khẩu không khớp')
        return self
