"""
Shared enum types for models.
"""
from __future__ import annotations

import enum


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    TEACHER = "teacher"
    STUDENT = "student"


class QuestionType(str, enum.Enum):
    MCQ = "mcq"
    TRUE_FALSE = "true_false"
    FILL_BLANK = "fill_blank"


class QuestionSource(str, enum.Enum):
    AI = "ai"
    MANUAL = "manual"
    IMPORTED = "imported"


class ExamScheduleStatus(str, enum.Enum):
    UPCOMING = "upcoming"
    IN_PROGRESS = "in_progress"
    CLOSED = "closed"


class ExamSubmissionStatus(str, enum.Enum):
    IN_PROGRESS = "in_progress"
    SUBMITTED = "submitted"


class TestStatus(str, enum.Enum):
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    CLOSED = "closed"
    ARCHIVED = "archived"


class TestSubmissionStatus(str, enum.Enum):
    IN_PROGRESS = "in_progress"
    SUBMITTED = "submitted"


class AntiCheatMode(str, enum.Enum):
    BLOCK_TAB_SWITCH = "block_tab_switch"
    DETECT_TAB_SWITCH = "detect_tab_switch"
    BLOCK_COPY_PASTE = "block_copy_paste"
    WARNING_AUTO_SUBMIT = "warning_auto_submit"


class ClassroomStatus(str, enum.Enum):
    OPEN = "open"
    LOCKED = "locked"
    CLOSED = "closed"
