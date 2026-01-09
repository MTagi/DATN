"""
Question Service
Business logic and data access layer for Question
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models import Question, AnswerOption, Topic
import json
import logging

logger = logging.getLogger(__name__)


class QuestionService:
    """Service for Question business logic and data access"""

    def __init__(self, session: Session):
        self.session = session
        self._embedder = None  # Lazy load embedder

    def _get_embedder(self):
        """Lazy load embedder to avoid loading model on import"""
        if self._embedder is None:
            from app.utils.rag.embeddings import Embedder
            self._embedder = Embedder()
        return self._embedder

    def _generate_embedding(self, content: str) -> str:
        """
        Generate embedding for question content
        Returns JSON string of embedding vector
        """
        try:
            embedder = self._get_embedder()
            embeddings = embedder.embed_texts([content])
            # Convert to JSON string for storage
            return json.dumps(embeddings[0])
        except Exception as e:
            logger.warning(f"Failed to generate embedding: {e}")
            return None

    def _build_embedding_text(
        self,
        data: Dict[str, Any],
        entity: Optional[Question] = None
    ) -> Optional[str]:
        content = data.get("content") or (entity.content if entity else None)
        if not content:
            return None

        topic_name = None
        topic_id = data.get("topic_id") or (entity.topic_id if entity else None)
        if topic_id:
            topic = self.session.get(Topic, topic_id)
            if topic:
                topic_name = topic.name

        difficulty = data.get("bloom_level") or data.get("difficulty") or (
            entity.bloom_level if entity else None
        )
        question_type = data.get("type") or data.get("question_type") or (
            entity.type if entity else None
        )
        description = data.get("description") or (entity.description if entity else None)

        parts = []
        header_bits = []
        if topic_name:
            header_bits.append(f"chủ đề {topic_name}")
        if difficulty:
            header_bits.append(f"mức độ {difficulty}")
        if question_type:
            header_bits.append(f"loại {question_type}")

        if header_bits:
            parts.append(f"Câu hỏi về {', '.join(header_bits)}.")
        else:
            parts.append("Câu hỏi.")

        if description:
            parts.append(f"Mô tả bổ sung: {description}.")

        parts.append(f"Nội dung: {content}")

        return " ".join(parts)

    def get_by_id(self, id: str | int) -> Optional[Question]:
        """Get Question by ID (excludes soft-deleted)"""
        question = self.session.get(Question, id)
        if question and not question.is_deleted:
            return question
        return None

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Question]:
        """Get all Questions with pagination (excludes soft-deleted)"""
        stmt = select(Question).where(Question.is_deleted == False).offset(skip).limit(limit)
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def search(
        self,
        subject_id: Optional[str] = None,
        topic_id: Optional[str] = None,
        grade_id: Optional[str] = None,
        bloom_level: Optional[str] = None,
        question_type: Optional[str] = None,
        search_text: Optional[str] = None,
        created_by: Optional[str] = None,
        skip: int = 0,
        limit: Optional[int] = 100
    ) -> List[Question]:
        """Search questions with filters"""
        stmt = select(Question).where(Question.is_deleted == False)

        if subject_id or grade_id:
            stmt = stmt.join(Topic, Question.topic_id == Topic.id)
        if subject_id:
            stmt = stmt.where(Topic.subject_id == subject_id)
        if topic_id:
            stmt = stmt.where(Question.topic_id == topic_id)
        if grade_id:
            stmt = stmt.where(Topic.grade_id == grade_id)
        if bloom_level:
            stmt = stmt.where(Question.bloom_level == bloom_level)
        if question_type:
            stmt = stmt.where(Question.type == question_type)
        if search_text:
            stmt = stmt.where(Question.content.ilike(f"%{search_text}%"))
        if created_by:
            stmt = stmt.where(Question.created_by == created_by)

        if limit is not None:
            stmt = stmt.offset(skip).limit(limit)
        elif skip:
            stmt = stmt.offset(skip)
        result = self.session.execute(stmt)
        return list(result.scalars().all())

    def create(self, data: Dict[str, Any]) -> Question:
        """
        Create new Question with auto-generated embedding
        """
        # Extract answers before creating Question (SQLAlchemy needs model objects)
        answers_data = data.pop('answers', [])
        data.pop("subject_id", None)
        data.pop("grade_id", None)
        if "topicsid" in data and "topic_id" not in data:
            data["topic_id"] = data.pop("topicsid")
        if "difficulty" in data and "bloom_level" not in data:
            data["bloom_level"] = data.pop("difficulty")
        if "question_type" in data and "type" not in data:
            data["type"] = data.pop("question_type")
        if isinstance(data.get("images"), (list, dict)):
            data["images"] = json.dumps(data["images"])

        # Generate embedding for question content + metadata
        if "embedding" not in data:
            embedding_text = self._build_embedding_text(data)
            if embedding_text:
                data["embedding"] = self._generate_embedding(embedding_text)

        entity = Question(**data)

        # Convert answer dicts to AnswerOption model objects
        if answers_data:
            answer_objects = [AnswerOption(**a) for a in answers_data]
            entity.answers = answer_objects

        self.session.add(entity)
        self.session.flush()
        return entity

    def update(self, id: str | int, data: Dict[str, Any]) -> Optional[Question]:
        """
        Update Question with auto-regenerated embedding if content changes
        """
        entity = self.get_by_id(id)
        if entity:
            # Extract answers before updating (SQLAlchemy needs model objects)
            answers_data = data.pop('answers', None)

            if "topicsid" in data and "topic_id" not in data:
                data["topic_id"] = data.pop("topicsid")
            if "difficulty" in data and "bloom_level" not in data:
                data["bloom_level"] = data.pop("difficulty")
            if "question_type" in data and "type" not in data:
                data["type"] = data.pop("question_type")
            if isinstance(data.get("images"), (list, dict)):
                data["images"] = json.dumps(data["images"])

            data.pop("subject_id", None)
            data.pop("grade_id", None)

            # If embedding inputs change, regenerate embedding
            embedding_keys = {"content", "topic_id", "bloom_level", "type", "description"}
            if embedding_keys.intersection(data):
                embedding_text = self._build_embedding_text(data, entity)
                if embedding_text:
                    data["embedding"] = self._generate_embedding(embedding_text)

            for key, value in data.items():
                if hasattr(entity, key):
                    setattr(entity, key, value)

            # Update answers if provided
            if answers_data is not None:
                # Remove old answers
                entity.answers.clear()
                # Add new answers
                answer_objects = [AnswerOption(**a) for a in answers_data]
                entity.answers = answer_objects

            self.session.flush()
        return entity

    def delete(self, id: str | int) -> bool:
        """Soft delete Question (set is_deleted = True)"""
        entity = self.session.get(Question, id)
        if entity and not entity.is_deleted:
            entity.is_deleted = True
            self.session.flush()
            return True
        return False

    def bulk_delete(self, ids: List[str]) -> int:
        """Soft delete multiple questions. Returns count of deleted questions."""
        deleted_count = 0
        for question_id in ids:
            entity = self.session.get(Question, question_id)
            if entity and not entity.is_deleted:
                entity.is_deleted = True
                deleted_count += 1
        self.session.flush()
        return deleted_count

    def restore(self, id: str | int) -> Optional[Question]:
        """Restore a soft-deleted question"""
        entity = self.session.get(Question, id)
        if entity and entity.is_deleted:
            entity.is_deleted = False
            self.session.flush()
            return entity
        return None

    def hard_delete(self, id: str | int) -> bool:
        """Permanently delete a question"""
        entity = self.session.get(Question, id)
        if entity:
            self.session.delete(entity)
            self.session.flush()
            return True
        return False
