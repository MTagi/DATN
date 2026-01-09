"""
User Model
"""
from datetime import datetime
from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.utils.db.base import Base
from app.models.shared.enums import UserRole


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    google_id: Mapped[str | None] = mapped_column(String(255), unique=True, nullable=True, index=True)
    password: Mapped[str | None] = mapped_column(String(255), nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    role: Mapped['UserRole | None'] = mapped_column(Enum(UserRole, values_callable=lambda x: [e.value for e in x]), nullable=True, default=None)
    school: Mapped[str | None] = mapped_column(String(255), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    rolesid: Mapped[int | None] = mapped_column(Integer, ForeignKey("roles.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )

    role_ref: Mapped["Role | None"] = relationship("Role", back_populates="users")

    @property
    def avatar(self) -> str | None:
        """Alias for avatar_url to match schema"""
        return self.avatar_url
