"""
Script to run migration for creating exam tables
"""
import os
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy import create_engine, text


def run_migration():
    """Run the migration SQL script"""
    # Database URL
    database_url = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:1805/testbank"
    )

    print(f"Connecting to database: {database_url}")

    # Create engine
    engine = create_engine(database_url)

    # Read migration file
    migration_file = Path(__file__).parent / "MIGRATION_CREATE_EXAM_TABLES.sql"
    print(f"Reading migration file: {migration_file}")

    with open(migration_file, 'r') as f:
        migration_sql = f.read()

    # Execute migration
    print("Executing migration...")
    try:
        with engine.begin() as connection:
            # Execute the entire migration as a single transaction
            # Remove comments but keep the full SQL structure
            lines = []
            for line in migration_sql.split('\n'):
                # Skip comment-only lines
                stripped = line.strip()
                if stripped and not stripped.startswith('--'):
                    lines.append(line)

            clean_sql = '\n'.join(lines)
            if clean_sql.strip():
                print("Executing full migration script...")
                connection.execute(text(clean_sql))

        print("Migration completed successfully!")

        # Verification
        print("\nVerifying migration...")
        with engine.connect() as connection:
            # Check if tables are created
            result = connection.execute(text("""
                SELECT table_name FROM information_schema.tables
                WHERE table_schema = 'public'
                AND table_name IN ('exams', 'exam_questions');
            """))
            created_tables = [row[0] for row in result]
            print(f"✓ Created tables: {created_tables}")

            # Check indexes
            result = connection.execute(text("""
                SELECT indexname FROM pg_indexes
                WHERE tablename IN ('exams', 'exam_questions');
            """))
            indexes = [row[0] for row in result]
            print(f"✓ Created indexes: {len(indexes)} indexes")

            # Check triggers
            result = connection.execute(text("""
                SELECT trigger_name FROM information_schema.triggers
                WHERE event_object_table IN ('exams', 'exam_questions');
            """))
            triggers = [row[0] for row in result]
            print(f"✓ Created triggers: {triggers}")

    except Exception as e:
        print(f"ERROR: Migration failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    run_migration()
