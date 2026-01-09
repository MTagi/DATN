"""
Admin Schemas
Schemas for admin dashboard and user management
"""
from datetime import datetime, date
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, EmailStr


# ==================== User Management Schemas ====================

class AdminUserCreate(BaseModel):
    """Create user by admin"""
    email: EmailStr
    password: str
    full_name: str
    role: str = "teacher"  # teacher or admin


class AdminUserUpdate(BaseModel):
    """Update user by admin"""
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None


class AdminUserResponse(BaseModel):
    """User response for admin"""
    id: str
    email: str
    full_name: Optional[str] = None
    role: str
    is_active: bool
    created_at: datetime
    last_login: Optional[datetime] = None

    # Statistics
    question_count: int = 0
    exam_count: int = 0
    library_count: int = 0

    class Config:
        from_attributes = True


class AdminUserListResponse(BaseModel):
    """Paginated user list"""
    users: List[AdminUserResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class AdminResetPasswordRequest(BaseModel):
    """Reset user password"""
    new_password: str


# ==================== Statistics Schemas ====================

class TimeRange(BaseModel):
    """Time range for statistics"""
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class UserStatistics(BaseModel):
    """User statistics"""
    total_users: int
    total_teachers: int
    total_admins: int
    active_users: int
    inactive_users: int
    new_users_today: int
    new_users_this_week: int
    new_users_this_month: int

    # Trend data
    user_growth: List[Dict[str, Any]] = []  # [{date, count}]


class QuestionStatistics(BaseModel):
    """Question bank statistics"""
    total_questions: int
    active_questions: int
    deleted_questions: int
    ai_generated: int
    manual_created: int

    # Distribution
    by_subject: Dict[str, int] = {}
    by_bloom_level: Dict[str, int] = {}
    by_question_type: Dict[str, int] = {}
    by_grade: Dict[str, int] = {}

    # Trend
    questions_today: int = 0
    questions_this_week: int = 0
    questions_this_month: int = 0
    question_growth: List[Dict[str, Any]] = []


class ExamStatistics(BaseModel):
    """Exam statistics"""
    total_exams: int
    ai_generated: int
    manual_created: int
    avg_questions_per_exam: float

    # Distribution
    by_subject: Dict[str, int] = {}

    # Trend
    exams_today: int = 0
    exams_this_week: int = 0
    exams_this_month: int = 0
    exam_growth: List[Dict[str, Any]] = []


class DocumentStatistics(BaseModel):
    """Document library statistics"""
    total_libraries: int
    total_files: int
    total_file_size_mb: float

    # Processing status
    files_pending: int
    files_processing: int
    files_indexed: int
    files_error: int

    # Graph stats
    graph_documents: int = 0
    graph_chunks: int = 0


class AIUsageStatistics(BaseModel):
    """AI/LLM usage statistics"""
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    success_rate: float = 0.0

    # By feature
    question_generations: int = 0
    exam_generations: int = 0
    chat_requests: int = 0

    # By provider
    by_provider: Dict[str, int] = {}


class SystemHealthStatistics(BaseModel):
    """System health statistics"""
    database_size_mb: float = 0.0
    total_api_requests_today: int = 0
    avg_response_time_ms: float = 0.0
    error_rate: float = 0.0

    # Service status
    postgres_status: str = "unknown"
    neo4j_status: str = "unknown"
    minio_status: str = "unknown"
    redis_status: str = "unknown"


class TopTeacher(BaseModel):
    """Top active teacher"""
    id: str
    full_name: str
    email: str
    question_count: int
    exam_count: int
    last_active: Optional[datetime] = None


class AdminDashboardResponse(BaseModel):
    """Complete admin dashboard data"""
    users: UserStatistics
    questions: QuestionStatistics
    exams: ExamStatistics
    documents: DocumentStatistics
    ai_usage: AIUsageStatistics
    system_health: SystemHealthStatistics
    top_teachers: List[TopTeacher] = []
    generated_at: datetime


# ==================== Activity Log Schemas ====================

class ActivityLogResponse(BaseModel):
    """Activity log entry"""
    id: str
    user_id: str
    user_email: str
    action: str
    resource_type: str
    resource_id: Optional[str] = None
    details: Optional[Dict[str, Any]] = None
    ip_address: Optional[str] = None
    created_at: datetime


class ActivityLogListResponse(BaseModel):
    """Paginated activity log"""
    logs: List[ActivityLogResponse]
    total: int
    page: int
    page_size: int
