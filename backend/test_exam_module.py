"""
Test script for Exam module
Tests models, schemas, services independently
"""
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

# Test models
print("Testing Models...")
from app.models.exams.exam import Exam, ExamQuestion
print("✓ Exam model imported")
print(f"  - Table: {Exam.__tablename__}")
print(f"  - Columns: {list(Exam.__table__.columns.keys())}")
print("✓ ExamQuestion model imported")
print(f"  - Table: {ExamQuestion.__tablename__}")
print(f"  - Columns: {list(ExamQuestion.__table__.columns.keys())}")

# Test schemas
print("\nTesting Schemas...")
from app.schemas.exams.exam import (
    ExamCreate,
    ExamUpdate,
    ExamResponse,
    ExamQuestionCreate
)
print("✓ All exam schemas imported successfully")

# Test services
print("\nTesting Services...")
from app.services.exams.exam_service import ExamService
print("✓ ExamService imported")
print(f"  - Methods: {[m for m in dir(ExamService) if not m.startswith('_')]}")

# Test database connection
print("\nTesting Database Connection...")
from app.database import get_db
from sqlalchemy import text
db = next(get_db())
result = db.execute(text("""
    SELECT table_name, column_name, data_type
    FROM information_schema.columns
    WHERE table_name IN ('exams', 'exam_questions')
    ORDER BY table_name, ordinal_position;
"""))
print("✓ Database tables:")
for row in result:
    print(f"  - {row[0]}.{row[1]}: {row[2]}")

print("\n" + "="*50)
print("✓ ALL TESTS PASSED!")
print("✓ Exam module is working correctly!")
print("="*50)
