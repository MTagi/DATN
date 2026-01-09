"""
Backfill embeddings for questions.

Usage:
  python backend/scripts/backfill_question_embeddings.py --batch-size 100
"""
import argparse
import sys

sys.path.append(".")

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Question
from app.services.questions.question_service import QuestionService


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Backfill question embeddings.")
    parser.add_argument("--batch-size", type=int, default=100, help="Number of questions per batch.")
    parser.add_argument("--max-count", type=int, default=0, help="Stop after updating this many embeddings.")
    parser.add_argument(
        "--regenerate-all",
        action="store_true",
        help="Regenerate embeddings for all non-deleted questions.",
    )
    parser.add_argument("--dry-run", action="store_true", help="Compute embeddings without saving.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    only_missing = not args.regenerate_all
    max_count = args.max_count if args.max_count > 0 else None

    db = SessionLocal()
    service = QuestionService(db)

    updated = 0
    processed = 0
    offset = 0
    batch_index = 0

    try:
        while True:
            stmt = select(Question).where(Question.is_deleted == False)
            if only_missing:
                stmt = stmt.where(Question.embedding.is_(None))
            stmt = stmt.order_by(Question.id)
            if not only_missing:
                stmt = stmt.offset(offset)
            stmt = stmt.limit(args.batch_size)

            questions = db.execute(stmt).scalars().all()
            if not questions:
                break

            batch_index += 1
            updated_in_batch = 0

            for question in questions:
                processed += 1
                embedding_text = service._build_embedding_text({}, question)
                if not embedding_text:
                    continue
                embedding = service._generate_embedding(embedding_text)
                if not embedding:
                    continue
                if not args.dry_run:
                    question.embedding = embedding
                updated += 1
                updated_in_batch += 1
                if max_count and updated >= max_count:
                    break

            if args.dry_run:
                db.rollback()
            else:
                db.commit()

            print(f"Batch {batch_index}: updated {updated_in_batch} embeddings")

            if not only_missing:
                offset += len(questions)

            if max_count and updated >= max_count:
                break

            if only_missing and updated_in_batch == 0:
                print("No embeddings updated in this batch; stopping to avoid loop.")
                break
    finally:
        db.close()

    print(f"Processed {processed} questions, updated {updated} embeddings")


if __name__ == "__main__":
    main()
