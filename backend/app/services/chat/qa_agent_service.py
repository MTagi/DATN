"""
Q&A Agent Service
AI Agent for answering questions about the question bank system
Uses database context + document libraries (RAG) to provide intelligent answers
"""
import logging
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import select, func

from app.utils.llm.manager import LLMManager
from app.models import Question, Exam, Subject, Grade, Topic

logger = logging.getLogger(__name__)


class QAAgentService:
    """
    Q&A Agent for the TestBank system.
    Can answer questions about:
    - Question bank statistics
    - Exam information
    - Taxonomy (subjects, grades, topics)
    - Document libraries
    - System capabilities
    """

    SYSTEM_PROMPT = """Bạn là trợ lý AI của hệ thống Ngân hàng câu hỏi TestBank AI.
Bạn giúp giáo viên trả lời các câu hỏi về:
- Thống kê ngân hàng câu hỏi (số lượng câu hỏi theo môn, chủ đề, mức độ)
- Thông tin về các đề thi đã tạo
- Cấu trúc phân loại (môn học, khối lớp, chủ đề)
- Tài liệu tham khảo (nếu có)
- Hướng dẫn sử dụng hệ thống

Hãy trả lời ngắn gọn, chính xác và thân thiện bằng tiếng Việt.
Nếu không có thông tin, hãy nói rõ và gợi ý cách tìm thông tin phù hợp.

{context}
"""

    def __init__(self, db: Session, teacher_id: Optional[str] = None):
        self.db = db
        self.teacher_id = teacher_id
        self.llm_manager = LLMManager(preferred_providers=["OpenRouterProvider"])

    def answer(
        self,
        question: str,
        library_id: Optional[str] = None,
        include_stats: bool = True
    ) -> Dict[str, Any]:
        """
        Answer a question using database context and optionally document library.

        Args:
            question: The user's question
            library_id: Optional library ID for RAG search
            include_stats: Whether to include system statistics in context

        Returns:
            Dict with answer and metadata
        """
        try:
            # Build context
            context_parts = []

            # Add system stats if requested
            if include_stats:
                stats_context = self._get_stats_context()
                if stats_context:
                    context_parts.append(stats_context)

            # Add relevant context based on question
            relevant_context = self._get_relevant_context(question)
            if relevant_context:
                context_parts.append(relevant_context)

            # Add document library context if specified
            if library_id:
                doc_context = self._get_document_context(question, library_id)
                if doc_context:
                    context_parts.append(f"Thông tin từ tài liệu tham khảo:\n{doc_context}")

            # Combine context
            full_context = "\n\n".join(context_parts) if context_parts else ""

            # Build prompt
            system_prompt = self.SYSTEM_PROMPT.format(
                context=f"Thông tin hệ thống:\n{full_context}" if full_context else ""
            )

            prompt = f"{system_prompt}\n\nCâu hỏi của giáo viên: {question}\n\nTrả lời:"

            # Get response from LLM
            response = self.llm_manager.get_response(prompt)

            return {
                "answer": response.strip(),
                "question": question,
                "sources": {
                    "database_stats": include_stats,
                    "library_id": library_id
                }
            }

        except Exception as e:
            logger.error(f"Error in QA Agent: {e}")
            return {
                "answer": "Xin lỗi, tôi gặp lỗi khi xử lý câu hỏi. Vui lòng thử lại sau.",
                "question": question,
                "error": str(e)
            }

    def _get_stats_context(self) -> str:
        """Get system statistics as context"""
        try:
            stats = []

            # Question count by teacher
            if self.teacher_id:
                q_count = self.db.execute(
                    select(func.count(Question.id))
                    .where(Question.created_by == self.teacher_id)
                    .where(Question.is_deleted == False)
                ).scalar() or 0
                stats.append(f"Số câu hỏi của bạn: {q_count}")

            # Total questions
            total_q = self.db.execute(
                select(func.count(Question.id))
                .where(Question.is_deleted == False)
            ).scalar() or 0
            stats.append(f"Tổng số câu hỏi trong hệ thống: {total_q}")

            # Exams by teacher
            if self.teacher_id:
                exam_count = self.db.execute(
                    select(func.count(Exam.id))
                    .where(Exam.teacher_id == self.teacher_id)
                ).scalar() or 0
                stats.append(f"Số đề thi của bạn: {exam_count}")

            # Subjects
            subjects = self.db.execute(select(Subject)).scalars().all()
            if subjects:
                subject_names = [s.name for s in subjects[:5]]
                stats.append(f"Các môn học: {', '.join(subject_names)}" +
                           (f" và {len(subjects) - 5} môn khác" if len(subjects) > 5 else ""))

            # Grades
            grades = self.db.execute(select(Grade)).scalars().all()
            if grades:
                grade_names = [g.name for g in grades[:5]]
                stats.append(f"Các khối lớp: {', '.join(grade_names)}")

            return "\n".join(stats) if stats else ""

        except Exception as e:
            logger.warning(f"Error getting stats context: {e}")
            return ""

    def _get_relevant_context(self, question: str) -> str:
        """Get relevant context based on the question keywords"""
        try:
            context_parts = []
            question_lower = question.lower()

            # Check for question-related queries
            if any(kw in question_lower for kw in ["câu hỏi", "question", "ngân hàng"]):
                context_parts.append(self._get_question_context())

            # Check for exam-related queries
            if any(kw in question_lower for kw in ["đề thi", "exam", "bài kiểm tra"]):
                context_parts.append(self._get_exam_context())

            # Check for taxonomy queries
            if any(kw in question_lower for kw in ["môn", "subject", "chủ đề", "topic", "khối", "lớp"]):
                context_parts.append(self._get_taxonomy_context())

            # Check for Bloom level queries
            if any(kw in question_lower for kw in ["bloom", "mức độ", "nhớ", "hiểu", "vận dụng"]):
                context_parts.append(self._get_bloom_context())

            return "\n\n".join(filter(None, context_parts))

        except Exception as e:
            logger.warning(f"Error getting relevant context: {e}")
            return ""

    def _get_question_context(self) -> str:
        """Get question bank context"""
        try:
            # Question count by bloom level
            bloom_stats = self.db.execute(
                select(Question.bloom_level, func.count(Question.id))
                .where(Question.is_deleted == False)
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

            if bloom_stats:
                lines = ["Thống kê câu hỏi theo mức độ Bloom:"]
                for level, count in bloom_stats:
                    level_name = bloom_names.get(level, level) if level else "Chưa phân loại"
                    lines.append(f"  - {level_name}: {count} câu")
                return "\n".join(lines)

            return ""
        except Exception as e:
            logger.warning(f"Error getting question context: {e}")
            return ""

    def _get_exam_context(self) -> str:
        """Get exam context"""
        try:
            # Recent exams
            if self.teacher_id:
                recent_exams = self.db.execute(
                    select(Exam)
                    .where(Exam.teacher_id == self.teacher_id)
                    .order_by(Exam.created_at.desc())
                    .limit(5)
                ).scalars().all()

                if recent_exams:
                    lines = ["Các đề thi gần đây của bạn:"]
                    for exam in recent_exams:
                        lines.append(f"  - {exam.title} (tạo lúc: {exam.created_at.strftime('%d/%m/%Y')})")
                    return "\n".join(lines)

            return ""
        except Exception as e:
            logger.warning(f"Error getting exam context: {e}")
            return ""

    def _get_taxonomy_context(self) -> str:
        """Get taxonomy context"""
        try:
            lines = ["Cấu trúc phân loại hệ thống:"]

            # Subjects with topic count
            subjects = self.db.execute(select(Subject)).scalars().all()
            for subject in subjects[:5]:
                topic_count = self.db.execute(
                    select(func.count(Topic.id))
                    .where(Topic.subject_id == subject.id)
                ).scalar() or 0
                lines.append(f"  - {subject.name}: {topic_count} chủ đề")

            return "\n".join(lines)
        except Exception as e:
            logger.warning(f"Error getting taxonomy context: {e}")
            return ""

    def _get_bloom_context(self) -> str:
        """Get Bloom taxonomy explanation"""
        return """Các mức độ Bloom trong hệ thống:
  1. Nhớ (Remember): Câu hỏi kiểm tra khả năng nhớ thông tin
  2. Hiểu (Understand): Câu hỏi kiểm tra khả năng giải thích, diễn đạt
  3. Vận dụng (Apply): Câu hỏi yêu cầu áp dụng kiến thức vào tình huống mới
  4. Phân tích (Analyze): Câu hỏi yêu cầu phân tích, so sánh
  5. Đánh giá (Evaluate): Câu hỏi yêu cầu đưa ra nhận xét, đánh giá
  6. Sáng tạo (Create): Câu hỏi yêu cầu tạo ra ý tưởng, sản phẩm mới"""

    def _get_document_context(self, question: str, library_id: str) -> str:
        """Get context from document library using GraphRAG"""
        try:
            from app.utils.rag.graph_rag import GraphRAGService

            rag_service = GraphRAGService()
            context = rag_service.query(
                query=question,
                library_id=library_id,
                top_k=3
            )
            return context
        except Exception as e:
            logger.warning(f"Error getting document context: {e}")
            return ""

    def get_suggestions(self) -> List[str]:
        """Get suggested questions for the user"""
        return [
            "Tôi có bao nhiêu câu hỏi trong ngân hàng?",
            "Thống kê câu hỏi theo mức độ Bloom?",
            "Các môn học có trong hệ thống là gì?",
            "Làm sao để tạo đề thi bằng AI?",
            "Cách sử dụng tài liệu tham khảo để tạo câu hỏi?",
            "Các đề thi gần đây của tôi?"
        ]
