from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Application
    app_env: str = Field(default="development", env="APP_ENV")

    # Database
    database_url: str = Field(
        default="postgresql://postgres:postgres@localhost:5554/question_bank",
        env="DATABASE_URL",
    )

    # AI Provider Configuration
    ai_provider: str = Field(default="gemini", env="AI_PROVIDER")  # "openai" or "gemini"
    ai_model_name: str = Field(default="gemini-flash-latest", env="AI_MODEL_NAME")

    # OpenAI (backward compatibility)
    openai_api_key: str = Field(default="", env="OPENAI_API_KEY")

    # Gemini
    gemini_api_key: str = Field(default="", env="GEMINI_API_KEY")

    # Legacy support
    llm_model_name: Optional[str] = Field(default=None, env="LLM_MODEL_NAME")

    # JWT Configuration
    secret_key: str = Field(
        default="change-me-in-env",  # Will be overridden by validator if env var exists
        env="APP_SECRET_KEY"  # Also checks SECRET_KEY in validator
    )
    algorithm: str = Field(default="HS256", env="JWT_ALGORITHM")
    access_token_expire_minutes: int = Field(default=60, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    refresh_token_expire_days: int = Field(default=7, env="REFRESH_TOKEN_EXPIRE_DAYS")
    reset_token_expire_minutes: int = Field(default=10, env="RESET_TOKEN_EXPIRE_MINUTES")

    # Google OAuth2 Configuration
    google_client_id: str = Field(default="", env="GOOGLE_CLIENT_ID")
    google_client_secret: str = Field(default="", env="GOOGLE_CLIENT_SECRET")
    google_redirect_uri: str = Field(
        default="http://localhost/auth/google/callback",
        env="GOOGLE_REDIRECT_URI"
    )
    google_credentials_file: Optional[str] = Field(
        default="/app/OAuth/client_secret_107113254271-41nv8go9hgiraf0nbiphnje7epnq0hc8.apps.googleusercontent.com.json",
        env="GOOGLE_CREDENTIALS_FILE",
    )

    # Frontend configuration
    frontend_base_url: str = Field(default="http://localhost", env="FRONTEND_BASE_URL")

    # SMTP (optional)
    smtp_host: Optional[str] = Field(default=None, env="SMTP_HOST")
    smtp_port: Optional[int] = Field(default=None, env="SMTP_PORT")
    smtp_user: Optional[str] = Field(default=None, env="SMTP_USER")
    smtp_password: Optional[str] = Field(default=None, env="SMTP_PASSWORD")
    smtp_from: Optional[str] = Field(default=None, env="SMTP_FROM")

    # MinIO (object storage)
    minio_endpoint: str = Field(default="minio:9000", env="MINIO_ENDPOINT")
    minio_access_key: str = Field(default="minioadmin", env="MINIO_ACCESS_KEY")
    minio_secret_key: str = Field(default="minioadmin", env="MINIO_SECRET_KEY")
    minio_bucket: str = Field(default="eduai-media", env="MINIO_BUCKET")
    minio_secure: bool = Field(default=False, env="MINIO_SECURE")
    minio_public_url: Optional[str] = Field(default=None, env="MINIO_PUBLIC_URL")
    minio_public_read: bool = Field(default=True, env="MINIO_PUBLIC_READ")

    model_config = {
        "env_file": ".env",
        "case_sensitive": False,
        "extra": "ignore",
    }

    @model_validator(mode="before")
    @classmethod
    def normalize_smtp_port(cls, values: dict) -> dict:
        """Treat empty SMTP port values as unset so the field stays optional."""
        smtp_port = values.get("smtp_port")
        if isinstance(smtp_port, str) and not smtp_port.strip():
            values["smtp_port"] = None
        return values

    @model_validator(mode='before')
    @classmethod
    def set_secret_key_from_env(cls, values: dict) -> dict:
        """Set secret_key from APP_SECRET_KEY or SECRET_KEY env var."""
        import os
        if not values.get("secret_key"):
            values["secret_key"] = os.getenv("APP_SECRET_KEY") or os.getenv("SECRET_KEY") or "change-me-in-env"
        return values
    
    @model_validator(mode='before')
    @classmethod
    def load_google_credentials_file(cls, values: dict) -> dict:
        """
        Allow Google client_id/secret to be sourced from a credentials JSON file
        if env vars are not provided (or are empty).
        """
        client_id = values.get("google_client_id")
        client_secret = values.get("google_client_secret")
        credentials_file = values.get("google_credentials_file")

        if (client_id and client_secret) or not credentials_file:
            return values

        path = Path(credentials_file)
        if not path.is_file():
            # Try resolving relative to project root (use current working dir)
            alt_path = Path.cwd() / credentials_file
            path = alt_path if alt_path.is_file() else path

        try:
            if path.is_file():
                data = json.loads(path.read_text())
                web = data.get("web") or {}
                values.setdefault("google_client_id", web.get("client_id", ""))
                values.setdefault("google_client_secret", web.get("client_secret", ""))
        except Exception:
            # Silently ignore file read/parse errors; env vars remain authoritative
            pass

        return values

    def get_ai_api_key(self) -> str:
        """Get the appropriate API key based on selected provider."""
        if self.ai_provider.lower() == "openai":
            return self.openai_api_key
        elif self.ai_provider.lower() == "gemini":
            return self.gemini_api_key
        else:
            # Default to Gemini
            return self.gemini_api_key

    def get_ai_model_name(self) -> str:
        """Get the appropriate model name for the selected provider.

        LLM_MODEL_NAME is a legacy override used mainly for OpenAI/LLM Hub setups.
        When AI_PROVIDER=gemini, ignore legacy OpenAI defaults (e.g. gpt-4).
        """
        provider = (self.ai_provider or "gemini").lower()
        candidate = self.llm_model_name or self.ai_model_name
        lower_candidate = (candidate or "").lower()

        if provider == "gemini":
            # Backward-compatible mapping for old 1.5 names
            if lower_candidate in {"gemini-1.5-flash", "gemini-1.5-flash-latest"}:
                return "gemini-flash-latest"
            if lower_candidate in {"gemini-1.5-pro", "gemini-pro"}:
                return "gemini-pro-latest"
            if "gemini" in lower_candidate:
                return candidate
            return "gemini-flash-latest"

        if provider == "openai":
            if "gemini" not in lower_candidate:
                return candidate
            return "gpt-4"

        return candidate


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
