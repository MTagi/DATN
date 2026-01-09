"""
Database Models
All SQLAlchemy ORM models organized by feature modules
"""

# Base utilities
from app.models.shared.base import generate_uuid

# Enums
from app.models.shared.enums import (
    UserRole,
    QuestionType,
)

# User & Auth
from app.models.auth.role import Role
from app.models.auth.user import User
from app.models.auth.auth import (
    RefreshToken,
    PasswordResetToken,
)

# Taxonomy
from app.models.taxonomy.taxonomy import (
    Subject,
    Grade,
    Topic,
)

# Questions
from app.models.questions.question import (
    Question,
    AnswerOption,
)

# Exams (Question Bank)
from app.models.exams.exam import (
    Exam,
    ExamQuestion,
)

# Document Library
from app.models.documents.reference import (
    DocumentLibrary,
    DocumentFile,
)

# Chatbot
from app.models.chat.chat import ChatbotChatHistory

# Export all
__all__ = [
    # Base
    "generate_uuid",
    # Enums
    "UserRole",
    "QuestionType",
    "Role",
    # Models
    "User",
    "RefreshToken",
    "PasswordResetToken",
    "Subject",
    "Grade",
    "Topic",
    "Question",
    "AnswerOption",
    "Exam",
    "ExamQuestion",
    "DocumentLibrary",
    "DocumentFile",
    "ChatbotChatHistory",
]
