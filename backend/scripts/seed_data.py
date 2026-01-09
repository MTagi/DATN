"""
Seed Initial Data - Subjects, Grades, and Topics
"""
import sys
sys.path.append('.')

from app.infrastructure.db.session import SessionLocal
from app.models import Subject, Grade, Topic
from app.models.base import generate_uuid


def seed_grades():
    """Seed grades 1-12"""
    db = SessionLocal()
    try:
        print("Seeding grades...")
        for i in range(1, 13):
            existing = db.query(Grade).filter(Grade.id == i).first()
            if not existing:
                grade = Grade(id=i, name=f"Lớp {i}")
                db.add(grade)
        db.commit()
        print("✅ Grades seeded successfully!")
    finally:
        db.close()


def seed_subjects_and_topics():
    """Seed Vietnamese curriculum subjects and topics"""
    db = SessionLocal()
    try:
        print("Seeding subjects and topics...")

        subjects_data = {
            "Toán học": ["Số học", "Đại số", "Hình học", "Giải tích", "Xác suất thống kê"],
            "Ngữ văn": ["Văn học", "Tiếng Việt", "Làm văn", "Tác phẩm"],
            "Tiếng Anh": ["Ngữ pháp", "Từ vựng", "Đọc hiểu", "Nghe", "Viết"],
            "Vật lý": ["Cơ học", "Nhiệt học", "Điện học", "Quang học", "Vật lý hiện đại"],
            "Hóa học": ["Hóa vô cơ", "Hóa hữu cơ", "Hóa phân tích", "Hóa lý"],
            "Sinh học": ["Sinh học tế bào", "Di truyền học", "Sinh thái học", "Tiến hóa"],
            "Lịch sử": ["Lịch sử Việt Nam", "Lịch sử thế giới"],
            "Địa lý": ["Địa lý tự nhiên", "Địa lý kinh tế - xã hội", "Địa lý Việt Nam"],
            "Giáo dục công dân": ["Đạo đức", "Pháp luật", "Kỹ năng sống"],
            "Tin học": ["Tin học cơ bản", "Lập trình", "Ứng dụng"],
        }

        for subject_name, topics in subjects_data.items():
            # Check if subject exists
            subject = db.query(Subject).filter(Subject.name == subject_name).first()
            if not subject:
                subject = Subject(id=generate_uuid(), name=subject_name)
                db.add(subject)
                db.flush()  # Get the subject ID

            # Add topics
            for topic_name in topics:
                existing_topic = db.query(Topic).filter(
                    Topic.subject_id == subject.id,
                    Topic.name == topic_name
                ).first()
                if not existing_topic:
                    topic = Topic(
                        id=generate_uuid(),
                        subject_id=subject.id,
                        name=topic_name
                    )
                    db.add(topic)

        db.commit()
        print("✅ Subjects and topics seeded successfully!")
    finally:
        db.close()


def main():
    """Run all seed functions"""
    print("🌱 Starting database seeding...")
    seed_grades()
    seed_subjects_and_topics()
    print("🎉 All data seeded successfully!")


if __name__ == "__main__":
    main()
