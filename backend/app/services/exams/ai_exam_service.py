"""
AI Exam Generation Service
Uses AI to suggest questions for exams or create complete exams
Supports embedding-based question matching and auto-generation
"""
from typing import List, Dict, Any, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import select, and_
import json
import logging
import os
import numpy as np

from app.models import Exam, ExamQuestion, Question, Subject, Topic, Grade
from app.models.shared.base import generate_uuid

logger = logging.getLogger(__name__)
DEFAULT_SIMILARITY_THRESHOLD = float(
    os.environ.get("EXAM_SIMILARITY_THRESHOLD", os.environ.get("SIMILARITY_THRESHOLD", "0.05"))
)


class AIExamService:
    """Service for AI-powered exam generation"""

    def __init__(self, session: Session):
        self.session = session
        self._embedder = None

    def _get_embedder(self):
        """Lazy load embedder"""
        if self._embedder is None:
            from app.utils.rag.embeddings import Embedder
            self._embedder = Embedder()
        return self._embedder

    def _get_questions_by_criteria(
        self,
        subject_id: str,
        topic_ids: List[str],
        grade_id: str,
        bloom_level: Optional[str] = None,
        limit: int = 100
    ) -> List[Question]:
        """
        Get questions matching criteria from database
        """
        stmt = (
            select(Question)
            .join(Topic, Question.topic_id == Topic.id)
            .where(
                and_(
                    Topic.subject_id == subject_id,
                    Question.topic_id.in_(topic_ids),
                    Topic.grade_id == grade_id,
                    Question.is_deleted == False
                )
            )
        )

        if bloom_level:
            stmt = stmt.where(Question.bloom_level == bloom_level)

        stmt = stmt.limit(limit)
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def _calculate_similarity(self, embedding1: List[float], embedding2: List[float]) -> float:
        """Calculate cosine similarity between two embeddings"""
        try:
            a = np.array(embedding1)
            b = np.array(embedding2)
            return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
        except Exception:
            return 0.0

    def _normalize_requirements(self, requirements: Optional[List[Any]]) -> List[Dict[str, Any]]:
        """Normalize requirements into dicts with text/count."""
        if not requirements:
            return []
        normalized: List[Dict[str, Any]] = []
        for req in requirements:
            if isinstance(req, dict):
                text = req.get("text", "")
                count = req.get("count", 0)
            else:
                text = getattr(req, "text", "")
                count = getattr(req, "count", 0)
            if not isinstance(text, str) or not text.strip():
                continue
            try:
                count_value = int(count)
            except (TypeError, ValueError):
                continue
            if count_value <= 0:
                continue
            normalized.append({"text": text.strip(), "count": count_value})
        return normalized

    def _parse_question_embeddings(self, questions: List[Question]) -> Dict[str, List[float]]:
        """Parse question embeddings into usable vectors."""
        embeddings: Dict[str, List[float]] = {}
        for question in questions:
            if not question.embedding:
                continue
            try:
                vector = json.loads(question.embedding)
            except (json.JSONDecodeError, TypeError):
                continue
            if isinstance(vector, list) and vector:
                embeddings[question.id] = vector
        return embeddings

    def _select_questions_for_requirements(
        self,
        available_questions: List[Question],
        requirements: List[Dict[str, Any]],
        min_similarity: float
    ) -> Tuple[List[Question], List[Dict[str, Any]], int]:
        """
        Select questions for each requirement using embedding similarity.

        Returns:
            (selected_questions, requirement_details, total_missing)
        """
        min_similarity = max(0.0, min(1.0, min_similarity))
        if not available_questions or not requirements:
            missing = sum(req["count"] for req in requirements) if requirements else 0
            return [], [], missing

        try:
            embedder = self._get_embedder()
            requirement_texts = [req["text"] for req in requirements]
            requirement_embeddings = embedder.embed_texts(requirement_texts)
        except Exception as exc:
            logger.warning(f"Failed to embed requirements: {exc}")
            selected = []
            details = []
            used_ids = set()
            total_missing = 0
            for req in requirements:
                picks = []
                for question in available_questions:
                    if question.id in used_ids:
                        continue
                    picks.append(question)
                    used_ids.add(question.id)
                    if len(picks) >= req["count"]:
                        break
                selected.extend(picks)
                missing = max(0, req["count"] - len(picks))
                total_missing += missing
                details.append({
                    "requirement": req["text"],
                    "requested": req["count"],
                    "found": len(picks),
                    "missing": missing,
                    "avg_similarity": None,
                    "best_similarity": None,
                })
            return selected, details, total_missing

        question_embeddings = self._parse_question_embeddings(available_questions)
        selected_questions: List[Question] = []
        details: List[Dict[str, Any]] = []
        used_ids = set()
        total_missing = 0

        for req, req_embedding in zip(requirements, requirement_embeddings):
            scored_questions: List[Tuple[Question, float]] = []
            for question in available_questions:
                if question.id in used_ids:
                    continue
                q_embedding = question_embeddings.get(question.id)
                if not q_embedding:
                    continue
                similarity = self._calculate_similarity(req_embedding, q_embedding)
                if similarity >= min_similarity:
                    scored_questions.append((question, similarity))

            scored_questions.sort(key=lambda x: x[1], reverse=True)
            picks = scored_questions[: req["count"]]
            for question, _score in picks:
                used_ids.add(question.id)
                selected_questions.append(question)

            missing = max(0, req["count"] - len(picks))
            total_missing += missing
            avg_similarity = None
            best_similarity = None
            if picks:
                scores = [score for _, score in picks]
                avg_similarity = round(sum(scores) / len(scores), 4)
                best_similarity = round(max(scores), 4)

            details.append({
                "requirement": req["text"],
                "requested": req["count"],
                "found": len(picks),
                "missing": missing,
                "avg_similarity": avg_similarity,
                "best_similarity": best_similarity,
            })

        return selected_questions, details, total_missing

    def _select_questions_by_embedding(
        self,
        available_questions: List[Question],
        requirement_text: str,
        count: int
    ) -> List[Question]:
        """
        Select best matching questions using embedding similarity

        Args:
            available_questions: List of candidate questions
            requirement_text: Text describing the requirement
            count: Number of questions to select

        Returns:
            List of selected questions sorted by relevance
        """
        if not available_questions:
            return []

        try:
            embedder = self._get_embedder()
            # Get embedding for requirement
            req_embedding = embedder.embed_texts([requirement_text])[0]

            # Score each question by similarity
            scored_questions = []
            for question in available_questions:
                if question.embedding:
                    try:
                        q_embedding = json.loads(question.embedding)
                        similarity = self._calculate_similarity(req_embedding, q_embedding)
                        scored_questions.append((question, similarity))
                    except (json.JSONDecodeError, TypeError):
                        # If embedding is invalid, give low score
                        scored_questions.append((question, 0.0))
                else:
                    scored_questions.append((question, 0.0))

            # Sort by similarity (highest first)
            scored_questions.sort(key=lambda x: x[1], reverse=True)

            # Return top N questions
            return [q for q, _ in scored_questions[:count]]

        except Exception as e:
            logger.warning(f"Failed to use embedding matching: {e}")
            # Fallback to simple selection
            return available_questions[:count]

    def _generate_missing_questions(
        self,
        subject_id: str,
        topic_id: str,
        grade_id: str,
        bloom_level: str,
        count: int,
        teacher_id: str
    ) -> List[Question]:
        """
        Generate new questions using AI when bank doesn't have enough

        Returns:
            List of newly created Question objects
        """
        try:
            from app.services.questions.ai_question_service import AIQuestionService
            from app.services.questions.question_service import QuestionService

            ai_service = AIQuestionService(self.session)
            question_service = QuestionService(self.session)

            # Generate questions
            generated = ai_service.generate_questions(
                subject_id=subject_id,
                topic_id=topic_id,
                grade_id=grade_id,
                bloom_level=bloom_level,
                q_type="single_choice",
                num_questions=count
            )

            # Save generated questions
            new_questions = []
            for q_data in generated:
                q_data["created_by"] = teacher_id
                question = question_service.create(q_data)
                new_questions.append(question)

            self.session.flush()
            logger.info(f"Generated {len(new_questions)} new questions for bloom_level={bloom_level}")
            return new_questions

        except Exception as e:
            logger.error(f"Failed to generate questions: {e}")
            return []

    def generate_exam(
        self,
        teacher_id: str,
        title: str,
        subject_id: str,
        topic_ids: List[str],
        grade_id: str,
        num_questions: int,
        description: Optional[str] = None,
        difficulty_distribution: Optional[Dict[str, int]] = None,
        auto_generate_if_missing: bool = False,
        requirement_text: Optional[str] = None,
        requirements: Optional[List[Any]] = None
    ) -> Tuple[Exam, Dict[str, Any]]:
        """
        Generate exam using AI to select best questions with embedding matching

        Args:
            teacher_id: Teacher creating the exam
            title: Exam title
            subject_id: Subject ID
            topic_ids: List of topic IDs to include
            grade_id: Grade ID
            num_questions: Total number of questions
            description: Exam description
            difficulty_distribution: Distribution of Bloom levels
                Example: {"remember": 2, "understand": 3, "apply": 5}
            auto_generate_if_missing: Auto-generate new questions if not enough in bank
            requirement_text: Optional requirement text for embedding matching
            requirements: Optional matrix requirements for embedding-based selection

        Returns:
            Tuple of (Created Exam object, Report dict with details)
        """
        normalized_requirements = self._normalize_requirements(requirements)
        total_requested = (
            sum(req["count"] for req in normalized_requirements) if normalized_requirements else num_questions
        )

        report = {
            "total_requested": total_requested,
            "found_in_bank": 0,
            "generated_new": 0,
            "missing": 0,
            "details": []
        }

        # Create exam
        exam = Exam(
            id=generate_uuid(),
            teacher_id=teacher_id,
            subject_id=subject_id,
            grade_id=grade_id,
            title=title,
            description=description or f"Đề thi {total_requested} câu - AI generated"
        )
        self.session.add(exam)
        self.session.flush()

        # Requirement-based selection (matrix)
        if normalized_requirements:
            report["mode"] = "requirements"
            report["similarity_threshold"] = DEFAULT_SIMILARITY_THRESHOLD
            candidate_limit = min(max(total_requested * 10, 50), 500)
            available_questions = self._get_questions_by_criteria(
                subject_id=subject_id,
                topic_ids=topic_ids,
                grade_id=grade_id,
                limit=candidate_limit
            )

            selected_questions, requirement_details, missing = self._select_questions_for_requirements(
                available_questions=available_questions,
                requirements=normalized_requirements,
                min_similarity=DEFAULT_SIMILARITY_THRESHOLD
            )

            report["found_in_bank"] = len(selected_questions)
            report["missing"] = missing
            report["details"] = requirement_details

            order = 1
            for question in selected_questions:
                exam_question = ExamQuestion(
                    exam_id=exam.id,
                    question_id=question.id,
                    display_order=order,
                    points=1.0
                )
                self.session.add(exam_question)
                order += 1

            self.session.flush()

            if report["missing"] > 0:
                report["warning"] = (
                    f"Không thể tạo đủ {total_requested} câu hỏi theo ma trận yêu cầu. "
                    f"Đã tìm được {report['found_in_bank']}, thiếu {report['missing']} câu."
                )

            return exam, report

        report["mode"] = "distribution"

        # Default distribution if not provided
        if not difficulty_distribution:
            # Balanced distribution
            remember_count = max(1, num_questions // 5)
            understand_count = max(2, num_questions // 3)
            apply_count = num_questions - remember_count - understand_count
            difficulty_distribution = {
                "remember": remember_count,
                "understand": understand_count,
                "apply": apply_count
            }

        # Collect questions for each difficulty level
        selected_questions = []
        order = 1

        for bloom_level, count in difficulty_distribution.items():
            level_report = {
                "bloom_level": bloom_level,
                "requested": count,
                "found": 0,
                "generated": 0
            }

            # Get available questions for this bloom level
            available_questions = self._get_questions_by_criteria(
                subject_id=subject_id,
                topic_ids=topic_ids,
                grade_id=grade_id,
                bloom_level=bloom_level,
                limit=count * 3  # Get more than needed for better selection
            )

            # Use embedding-based selection if requirement text provided
            if requirement_text and available_questions:
                search_text = f"{requirement_text} - mức độ {bloom_level}"
                selected = self._select_questions_by_embedding(
                    available_questions, search_text, count
                )
            else:
                selected = available_questions[:count]

            level_report["found"] = len(selected)
            report["found_in_bank"] += len(selected)

            # Generate missing questions if enabled
            if auto_generate_if_missing and len(selected) < count:
                missing_count = count - len(selected)
                # Use first topic for generation
                gen_topic = topic_ids[0] if topic_ids else None
                if gen_topic:
                    new_questions = self._generate_missing_questions(
                        subject_id=subject_id,
                        topic_id=gen_topic,
                        grade_id=grade_id,
                        bloom_level=bloom_level,
                        count=missing_count,
                        teacher_id=teacher_id
                    )
                    selected.extend(new_questions)
                    level_report["generated"] = len(new_questions)
                    report["generated_new"] += len(new_questions)

            # Track missing
            if len(selected) < count:
                report["missing"] += count - len(selected)

            # Add to exam
            for question in selected:
                exam_question = ExamQuestion(
                    exam_id=exam.id,
                    question_id=question.id,
                    display_order=order,
                    points=1.0  # Default 1 point per question
                )
                self.session.add(exam_question)
                order += 1
                selected_questions.append(question)

            report["details"].append(level_report)

        self.session.flush()

        # Add warning if couldn't fulfill request
        if report["missing"] > 0:
            report["warning"] = (
                f"Không thể tạo đủ {num_questions} câu hỏi. "
                f"Đã tìm được {report['found_in_bank']}, tạo mới {report['generated_new']}, "
                f"thiếu {report['missing']} câu."
            )

        return exam, report

    def suggest_questions_for_exam(
        self,
        exam_id: str,
        num_questions: int,
        preferred_topics: Optional[List[str]] = None,
        difficulty_level: Optional[str] = None,
        search_text: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Suggest additional questions for an existing exam using embedding similarity

        Args:
            exam_id: Exam ID
            num_questions: Number of questions to suggest
            preferred_topics: Preferred topic IDs
            difficulty_level: Preferred Bloom level
            search_text: Optional search text for embedding matching

        Returns:
            List of suggested questions with metadata and similarity scores
        """
        # Get exam
        exam = self.session.get(Exam, exam_id)
        if not exam:
            return []

        # Get existing question IDs in exam
        existing_question_ids = [
            eq.question_id for eq in exam.exam_questions
        ]

        # Determine search criteria based on exam
        topic_ids = preferred_topics if preferred_topics else []

        # If no preferred topics, use topics from existing questions
        if not topic_ids:
            existing_questions = [
                self.session.get(Question, qid)
                for qid in existing_question_ids
            ]
            topic_ids = list(set([q.topic_id for q in existing_questions if q]))

        # Get available questions
        stmt = (
            select(Question)
            .join(Topic, Question.topic_id == Topic.id)
            .where(
                and_(
                    Topic.subject_id == exam.subject_id,
                    Question.is_deleted == False
                )
            )
        )

        if topic_ids:
            stmt = stmt.where(Question.topic_id.in_(topic_ids))
        if difficulty_level:
            stmt = stmt.where(Question.bloom_level == difficulty_level)

        stmt = stmt.limit(num_questions * 5)
        result = self.session.execute(stmt)
        available_questions = list(result.scalars().all())

        # Filter out questions already in exam
        available_questions = [
            q for q in available_questions
            if q.id not in existing_question_ids
        ]

        # Use embedding matching if search text provided
        if search_text:
            selected = self._select_questions_by_embedding(
                available_questions, search_text, num_questions
            )
        else:
            selected = available_questions[:num_questions]

        # Build suggestions with similarity scores
        suggestions = []
        for i, question in enumerate(selected):
            suggestion = {
                "question_id": question.id,
                "content": question.content,
                "bloom_level": str(question.bloom_level.value) if hasattr(question.bloom_level, 'value') else str(question.bloom_level),
                "topic_id": question.topic_id,
                "suggested_order": len(existing_question_ids) + i + 1,
                "suggested_points": 1.0
            }
            suggestions.append(suggestion)

        return suggestions
