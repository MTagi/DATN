from __future__ import annotations

from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import NullPool

from app.utils.config.settings import settings

# Create engine with connection pool settings
# pool_pre_ping=True to verify connections before using them
# pool_reset_on_return='commit' to reset connections properly
engine = create_engine(
    settings.database_url,
    echo=False,
    future=True,
    pool_pre_ping=True,  # Verify connections before using
    pool_recycle=3600,   # Recycle connections after 1 hour
    pool_reset_on_return='commit',  # Reset connections on return
    connect_args={
        "connect_timeout": 10,
        "options": "-c statement_timeout=30000"
    }
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def get_session() -> Generator[Session, None, None]:
    session: Session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


# Alias for common FastAPI pattern
def get_db() -> Generator[Session, None, None]:
    """Get database session for dependency injection."""
    yield from get_session()
