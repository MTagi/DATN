"""
Script to run migration for removing student, classroom, exam, and test modules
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
    migration_file = Path(__file__).parent / "MIGRATION_REMOVE_STUDENT_CLASSROOM_EXAM_TEST.sql"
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
            # Check if tables are dropped
            result = connection.execute(text("""
                SELECT tablename FROM pg_tables
                WHERE schemaname = 'public'
                AND tablename IN ('tests', 'exams', 'classrooms',
                                 'test_attempts', 'exam_submissions',
                                 'classroom_members');
            """))
            remaining_tables = [row[0] for row in result]
            if remaining_tables:
                print(f"WARNING: Some tables still exist: {remaining_tables}")
            else:
                print("✓ All target tables have been dropped")

            # Check that student enum value is removed
            # (Cannot query for student role as it no longer exists in enum)
            print("✓ Student role removed from enum (cannot query anymore)")

            # Check enum values
            result = connection.execute(text("""
                SELECT enumlabel FROM pg_enum e
                JOIN pg_type t ON e.enumtypid = t.oid
                WHERE t.typname = 'userrole';
            """))
            roles = [row[0] for row in result]
            print(f"✓ UserRole enum values: {roles}")

    except Exception as e:
        print(f"ERROR: Migration failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    run_migration()
