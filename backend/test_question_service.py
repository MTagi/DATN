"""
Test script for QuestionService.create
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from app.utils.db.base import Base
from app.models import Subject, Grade, Topic
from app.models.shared.base import generate_uuid
from app.services.questions.question_service import QuestionService


def test_create_question_service() -> None:
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SessionLocal = sessionmaker(bind=engine)

    # Ensure all models are registered
    import app.models  # noqa: F401

    Base.metadata.create_all(bind=engine)

    session = SessionLocal()
    try:
        subject_id = generate_uuid()
        grade_id = generate_uuid()
        topic_id = generate_uuid()

        session.add_all([
            Subject(id=subject_id, name="Math"),
            Grade(id=grade_id, name="Grade 1"),
            Topic(id=topic_id, name="Addition", subject_id=subject_id, grade_id=grade_id),
        ])
        session.flush()

        service = QuestionService(session)

        def fake_generate_embedding(content: str) -> str:
            return json.dumps([0.1, 0.2, 0.3])

        service._generate_embedding = fake_generate_embedding

        data = {
            "content": "2 + 2 = ?",
            "topic_id": topic_id,
            "difficulty": "easy",
            "question_type": "single_choice",
            "answers": [
                {"content": "3", "is_correct": False},
                {"content": "4", "is_correct": True},
            ],
        }

        question = service.create(data)
        session.commit()

        assert question.id
        assert question.embedding == json.dumps([0.1, 0.2, 0.3])
        assert question.bloom_level == "easy"
        assert question.type == "single_choice"
        assert len(question.answers) == 2

        print("QuestionService.create OK")
        print(f"  - id: {question.id}")
        print(f"  - embedding: {question.embedding}")
        print(f"  - answers: {len(question.answers)}")
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


if __name__ == "__main__":
    test_create_question_service()
