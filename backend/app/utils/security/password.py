from __future__ import annotations

import bcrypt

# bcrypt rejects secrets longer than 72 bytes
MAX_PASSWORD_BYTES = 72


class PasswordValidationError(ValueError):
    """Exception raised when password validation fails"""
    pass


def _validate_length(password: str) -> None:
    if len(password.encode("utf-8")) > MAX_PASSWORD_BYTES:
        raise PasswordValidationError("Mật khẩu tối đa 72 ký tự (giới hạn bcrypt), vui lòng rút gọn.")


def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    _validate_length(password)
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hashed password."""
    try:
        _validate_length(plain_password)
    except PasswordValidationError:
        # If incoming password is too long, immediate fail without bcrypt call
        return False
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
