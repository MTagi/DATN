"""
Document Library Models
For managing reference document libraries with GraphRAG integration
"""
from datetime import datetime
from typing import List, Optional

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Float,
    BigInteger,
    Integer,
    JSON,
    String,
    Table,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.utils.db.base import Base
from app.models.shared.enums import *
from app.models.shared.base import generate_uuid


class DocumentLibrary(Base):
    """Document library for teachers - each library corresponds to a graph in Neo4j"""
    __tablename__ = "document_libraries"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    teacher_id: Mapped[str] = mapped_column(String, ForeignKey("users.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    usersid: Mapped[str | None] = mapped_column(String, ForeignKey("users.id"), nullable=True)
    # Graph processing status: pending, processing, ready, error
    graph_status: Mapped[Optional[str]] = mapped_column(String(50), default="pending", nullable=True)
    graph_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=True)

    teacher: Mapped["User"] = relationship(
        "User",
        foreign_keys=[teacher_id],
    )
    files: Mapped[List["DocumentFile"]] = relationship(
        "DocumentFile", back_populates="library", cascade="all, delete-orphan"
    )


class DocumentFile(Base):
    """Files in a document library"""
    __tablename__ = "document_files"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    library_id: Mapped[str] = mapped_column(String, ForeignKey("document_libraries.id"), nullable=False)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_type: Mapped[str] = mapped_column(Text, nullable=False)
    file_url: Mapped[str] = mapped_column(String(500), nullable=False)
    file_size: Mapped[int] = mapped_column(BigInteger, default=0)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Processing status: pending, processing, indexed, error
    processing_status: Mapped[Optional[str]] = mapped_column(String(50), default="pending", nullable=True)
    processing_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    library: Mapped["DocumentLibrary"] = relationship("DocumentLibrary", back_populates="files")
