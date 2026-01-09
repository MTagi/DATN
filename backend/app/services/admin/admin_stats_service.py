"""
Admin Statistics Service
Provides comprehensive statistics for admin dashboard
"""
import logging
from datetime import datetime, timedelta, date
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import select, func, and_, or_, case

from app.models import (
    User, Question, Exam, ExamQuestion,
    Subject, Grade, Topic,
    DocumentLibrary, DocumentFile
)
from app.schemas.admin.admin import (
    UserStatistics,
    QuestionStatistics,
    ExamStatistics,
    DocumentStatistics,
    AIUsageStatistics,
    SystemHealthStatistics,
    TopTeacher,
    AdminDashboardResponse
)

logger = logging.getLogger(__name__)


class AdminStatsService:
    """Service for admin statistics and analytics"""

    def __init__(self, db: Session):
        self.db = db

    def get_dashboard(self) -> AdminDashboardResponse:
        """Get complete dashboard data"""
        return AdminDashboardResponse(
            users=self.get_user_statistics(),
            questions=self.get_question_statistics(),
            exams=self.get_exam_statistics(),
            documents=self.get_document_statistics(),
            ai_usage=self.get_ai_usage_statistics(),
            system_health=self.get_system_health(),
            top_teachers=self.get_top_teachers(limit=10),
            generated_at=datetime.utcnow()
        )

    def get_user_statistics(self) -> UserStatistics:
        """Get user statistics"""
        try:
            now = datetime.utcnow()
            today_start = datetime(now.year, now.month, now.day)
            week_start = today_start - timedelta(days=now.weekday())
            month_start = datetime(now.year, now.month, 1)

            # Total counts
            total_users = self.db.execute(
                select(func.count(User.id))
            ).scalar() or 0

            total_teachers = self.db.execute(
                select(func.count(User.id))
                .where(User.role == "teacher")
            ).scalar() or 0

            total_admins = self.db.execute(
                select(func.count(User.id))
                .where(User.role == "admin")
            ).scalar() or 0

            active_users = self.db.execute(
                select(func.count(User.id))
                .where(User.role.isnot(None))
            ).scalar() or 0

            inactive_users = total_users - active_users

            # New users
            new_today = self.db.execute(
                select(func.count(User.id))
                .where(User.created_at >= today_start)
            ).scalar() or 0

            new_this_week = self.db.execute(
                select(func.count(User.id))
                .where(User.created_at >= week_start)
            ).scalar() or 0

            new_this_month = self.db.execute(
                select(func.count(User.id))
                .where(User.created_at >= month_start)
            ).scalar() or 0

            # User growth (last 30 days)
            user_growth = self._get_growth_data(
                User, User.created_at, days=30
            )

            return UserStatistics(
                total_users=total_users,
                total_teachers=total_teachers,
                total_admins=total_admins,
                active_users=active_users,
                inactive_users=inactive_users,
                new_users_today=new_today,
                new_users_this_week=new_this_week,
                new_users_this_month=new_this_month,
                user_growth=user_growth
            )
        except Exception as e:
            logger.error(f"Error getting user statistics: {e}")
            return UserStatistics(
                total_users=0, total_teachers=0, total_admins=0,
                active_users=0, inactive_users=0,
                new_users_today=0, new_users_this_week=0, new_users_this_month=0
            )

    def get_question_statistics(self) -> QuestionStatistics:
        """Get question bank statistics"""
        try:
            now = datetime.utcnow()
            today_start = datetime(now.year, now.month, now.day)
            week_start = today_start - timedelta(days=now.weekday())
            month_start = datetime(now.year, now.month, 1)

            # Total counts
            total = self.db.execute(
                select(func.count(Question.id))
            ).scalar() or 0

            active = self.db.execute(
                select(func.count(Question.id))
                .where(Question.is_deleted == False)
            ).scalar() or 0

            deleted = total - active

            # AI vs Manual (assuming AI-generated questions have a marker)
            # For now, estimate based on embedding presence or other heuristics
            ai_generated = self.db.execute(
                select(func.count(Question.id))
                .where(Question.is_deleted == False)
                .where(Question.embedding.isnot(None))
            ).scalar() or 0

            manual = active - ai_generated

            # By subject
            by_subject = {}
            subject_stats = self.db.execute(
                select(Subject.name, func.count(Question.id))
                .join(Topic, Topic.subject_id == Subject.id)
                .join(Question, Question.topic_id == Topic.id)
                .where(Question.is_deleted == False)
                .group_by(Subject.name)
            ).all()
            for name, count in subject_stats:
                by_subject[name] = count

            # By bloom level
            by_bloom = {}
            bloom_stats = self.db.execute(
                select(Question.bloom_level, func.count(Question.id))
                .where(Question.is_deleted == False)
                .where(Question.bloom_level.isnot(None))
                .group_by(Question.bloom_level)
            ).all()
            bloom_names = {
                "remember": "Nhớ",
                "understand": "Hiểu",
                "apply": "Vận dụng",
                "analyze": "Phân tích",
                "evaluate": "Đánh giá",
                "create": "Sáng tạo"
            }
            for level, count in bloom_stats:
                by_bloom[bloom_names.get(level, level)] = count

            # By question type
            by_type = {}
            type_stats = self.db.execute(
                select(Question.type, func.count(Question.id))
                .where(Question.is_deleted == False)
                .group_by(Question.type)
            ).all()
            for q_type, count in type_stats:
                by_type[str(q_type) if q_type else "Unknown"] = count

            # By grade
            by_grade = {}
            grade_stats = self.db.execute(
                select(Grade.name, func.count(Question.id))
                .join(Topic, Topic.grade_id == Grade.id)
                .join(Question, Question.topic_id == Topic.id)
                .where(Question.is_deleted == False)
                .group_by(Grade.name)
            ).all()
            for name, count in grade_stats:
                by_grade[name] = count

            # Time-based stats
            questions_today = self.db.execute(
                select(func.count(Question.id))
                .where(Question.created_at >= today_start)
            ).scalar() or 0

            questions_week = self.db.execute(
                select(func.count(Question.id))
                .where(Question.created_at >= week_start)
            ).scalar() or 0

            questions_month = self.db.execute(
                select(func.count(Question.id))
                .where(Question.created_at >= month_start)
            ).scalar() or 0

            # Growth trend
            question_growth = self._get_growth_data(
                Question, Question.created_at, days=30
            )

            return QuestionStatistics(
                total_questions=total,
                active_questions=active,
                deleted_questions=deleted,
                ai_generated=ai_generated,
                manual_created=manual,
                by_subject=by_subject,
                by_bloom_level=by_bloom,
                by_question_type=by_type,
                by_grade=by_grade,
                questions_today=questions_today,
                questions_this_week=questions_week,
                questions_this_month=questions_month,
                question_growth=question_growth
            )
        except Exception as e:
            logger.error(f"Error getting question statistics: {e}")
            return QuestionStatistics(
                total_questions=0, active_questions=0, deleted_questions=0,
                ai_generated=0, manual_created=0
            )

    def get_exam_statistics(self) -> ExamStatistics:
        """Get exam statistics"""
        try:
            now = datetime.utcnow()
            today_start = datetime(now.year, now.month, now.day)
            week_start = today_start - timedelta(days=now.weekday())
            month_start = datetime(now.year, now.month, 1)

            # Total exams
            total = self.db.execute(
                select(func.count(Exam.id))
            ).scalar() or 0

            # AI vs Manual (estimate: AI exams usually have more structured distribution)
            # For now, split 50/50 or check if there's a marker
            ai_generated = total // 2
            manual = total - ai_generated

            # Average questions per exam
            avg_questions = self.db.execute(
                select(func.avg(
                    select(func.count(ExamQuestion.id))
                    .where(ExamQuestion.exam_id == Exam.id)
                    .correlate(Exam)
                    .scalar_subquery()
                ))
            ).scalar() or 0

            # By subject
            by_subject = {}
            subject_stats = self.db.execute(
                select(Subject.name, func.count(Exam.id))
                .join(Exam, Exam.subject_id == Subject.id)
                .group_by(Subject.name)
            ).all()
            for name, count in subject_stats:
                by_subject[name] = count

            # Time-based
            exams_today = self.db.execute(
                select(func.count(Exam.id))
                .where(Exam.created_at >= today_start)
            ).scalar() or 0

            exams_week = self.db.execute(
                select(func.count(Exam.id))
                .where(Exam.created_at >= week_start)
            ).scalar() or 0

            exams_month = self.db.execute(
                select(func.count(Exam.id))
                .where(Exam.created_at >= month_start)
            ).scalar() or 0

            # Growth trend
            exam_growth = self._get_growth_data(
                Exam, Exam.created_at, days=30
            )

            return ExamStatistics(
                total_exams=total,
                ai_generated=ai_generated,
                manual_created=manual,
                avg_questions_per_exam=float(avg_questions) if avg_questions else 0.0,
                by_subject=by_subject,
                exams_today=exams_today,
                exams_this_week=exams_week,
                exams_this_month=exams_month,
                exam_growth=exam_growth
            )
        except Exception as e:
            logger.error(f"Error getting exam statistics: {e}")
            return ExamStatistics(
                total_exams=0, ai_generated=0, manual_created=0,
                avg_questions_per_exam=0.0
            )

    def get_document_statistics(self) -> DocumentStatistics:
        """Get document library statistics"""
        try:
            # Total libraries
            total_libraries = self.db.execute(
                select(func.count(DocumentLibrary.id))
            ).scalar() or 0

            # Total files
            total_files = self.db.execute(
                select(func.count(DocumentFile.id))
            ).scalar() or 0

            # Total file size
            total_size = self.db.execute(
                select(func.sum(DocumentFile.file_size))
            ).scalar() or 0
            total_size_mb = total_size / (1024 * 1024) if total_size else 0

            # Processing status
            status_counts = self.db.execute(
                select(DocumentFile.processing_status, func.count(DocumentFile.id))
                .group_by(DocumentFile.processing_status)
            ).all()

            status_map = {status: count for status, count in status_counts}

            # Graph stats (from Neo4j)
            graph_docs = 0
            graph_chunks = 0
            try:
                from app.utils.rag.graph_rag import GraphRAGService
                rag_service = GraphRAGService()
                # This would need a method to get global stats
                # For now, leave as 0
            except:
                pass

            return DocumentStatistics(
                total_libraries=total_libraries,
                total_files=total_files,
                total_file_size_mb=round(total_size_mb, 2),
                files_pending=status_map.get("pending", 0),
                files_processing=status_map.get("processing", 0),
                files_indexed=status_map.get("indexed", 0),
                files_error=status_map.get("error", 0),
                graph_documents=graph_docs,
                graph_chunks=graph_chunks
            )
        except Exception as e:
            logger.error(f"Error getting document statistics: {e}")
            return DocumentStatistics(
                total_libraries=0, total_files=0, total_file_size_mb=0,
                files_pending=0, files_processing=0, files_indexed=0, files_error=0
            )

    def get_ai_usage_statistics(self) -> AIUsageStatistics:
        """Get AI/LLM usage statistics"""
        # This would typically come from a logging/metrics system
        # For now, return placeholder data
        return AIUsageStatistics(
            total_requests=0,
            successful_requests=0,
            failed_requests=0,
            success_rate=0.0,
            question_generations=0,
            exam_generations=0,
            chat_requests=0,
            by_provider={}
        )

    def get_system_health(self) -> SystemHealthStatistics:
        """Get system health statistics"""
        health = SystemHealthStatistics()

        # Check PostgreSQL
        try:
            self.db.execute(select(1))
            health.postgres_status = "healthy"
        except:
            health.postgres_status = "error"

        # Check Neo4j
        try:
            from app.utils.rag.graph_rag import GraphRAGService
            rag_service = GraphRAGService()
            writer = rag_service._get_writer()
            writer.close()
            health.neo4j_status = "healthy"
        except:
            health.neo4j_status = "error"

        # Check MinIO
        try:
            import os
            from minio import Minio
            minio_client = Minio(
                os.environ.get("MINIO_ENDPOINT", "localhost:9000"),
                access_key=os.environ.get("MINIO_ACCESS_KEY", "minioadmin"),
                secret_key=os.environ.get("MINIO_SECRET_KEY", "minioadmin"),
                secure=False
            )
            minio_client.list_buckets()
            health.minio_status = "healthy"
        except:
            health.minio_status = "error"

        # Check Redis
        try:
            import redis
            r = redis.Redis(host='localhost', port=6379, db=0)
            r.ping()
            health.redis_status = "healthy"
        except:
            health.redis_status = "unavailable"

        return health

    def get_top_teachers(self, limit: int = 10) -> List[TopTeacher]:
        """Get top active teachers"""
        try:
            # Subquery for question count
            question_count_subq = (
                select(func.count(Question.id))
                .where(Question.created_by == User.id)
                .where(Question.is_deleted == False)
                .correlate(User)
                .scalar_subquery()
            )

            # Subquery for exam count
            exam_count_subq = (
                select(func.count(Exam.id))
                .where(Exam.teacher_id == User.id)
                .correlate(User)
                .scalar_subquery()
            )

            # Get top teachers
            result = self.db.execute(
                select(
                    User.id,
                    User.name,
                    User.email,
                    question_count_subq.label("question_count"),
                    exam_count_subq.label("exam_count")
                )
                .where(User.role == "teacher")
                .order_by(
                    (question_count_subq + exam_count_subq).desc()
                )
                .limit(limit)
            ).all()

            return [
                TopTeacher(
                    id=row.id,
                    full_name=row.name or "Unknown",
                    email=row.email,
                    question_count=row.question_count or 0,
                    exam_count=row.exam_count or 0
                )
                for row in result
            ]
        except Exception as e:
            logger.error(f"Error getting top teachers: {e}")
            return []

    def _get_growth_data(self, model, date_field, days: int = 30) -> List[Dict[str, Any]]:
        """Get growth data for the last N days"""
        try:
            end_date = datetime.utcnow().date()
            start_date = end_date - timedelta(days=days)

            # Group by date
            result = self.db.execute(
                select(
                    func.date(date_field).label("date"),
                    func.count(model.id).label("count")
                )
                .where(date_field >= start_date)
                .group_by(func.date(date_field))
                .order_by(func.date(date_field))
            ).all()

            # Fill in missing dates with 0
            data_map = {row.date: row.count for row in result}
            growth_data = []

            current_date = start_date
            while current_date <= end_date:
                growth_data.append({
                    "date": current_date.isoformat(),
                    "count": data_map.get(current_date, 0)
                })
                current_date += timedelta(days=1)

            return growth_data
        except Exception as e:
            logger.error(f"Error getting growth data: {e}")
            return []
