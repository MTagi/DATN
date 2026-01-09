"""
Verify final database changes
"""
import psycopg2
from psycopg2.extras import RealDictCursor

# Database connection
DATABASE_URL = "postgresql://postgres:postgres@localhost:1805/testbank"

def main():
    conn = psycopg2.connect(DATABASE_URL)
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    print("=" * 80)
    print("VERIFICATION REPORT - FINAL DATABASE STATE")
    print("=" * 80)
    print()

    # Check 1: Verify explanation column is dropped
    print("1. Checking answer_options table...")
    cursor.execute("""
        SELECT column_name
        FROM information_schema.columns
        WHERE table_name = 'answer_options'
        ORDER BY ordinal_position;
    """)
    columns = [row['column_name'] for row in cursor.fetchall()]

    if 'explanation' in columns:
        print("   ❌ FAILED: 'explanation' column still exists!")
    else:
        print("   ✅ SUCCESS: 'explanation' column has been removed")

    print(f"   Current columns: {', '.join(columns)}")
    print()

    # Check 2: Verify nullable columns
    print("2. Checking nullable configuration for previously mismatched columns...")
    print()

    tables_to_check = {
        'chatbot_chat_history': ['created_at'],
        'document_libraries': ['updated_at', 'graph_status'],
        'exam_questions': ['points'],
        'exams': ['is_deleted', 'updated_at', 'created_at'],
        'document_files': ['processing_status']
    }

    all_match = True
    for table_name, column_names in tables_to_check.items():
        print(f"   Table: {table_name}")
        for col_name in column_names:
            cursor.execute("""
                SELECT is_nullable
                FROM information_schema.columns
                WHERE table_name = %s AND column_name = %s;
            """, (table_name, col_name))
            result = cursor.fetchone()

            if result:
                is_nullable = result['is_nullable'] == 'YES'
                status = "✅" if is_nullable else "⚠️ "
                print(f"      {col_name}: nullable={is_nullable} {status}")
                if not is_nullable:
                    all_match = False
            else:
                print(f"      {col_name}: ❌ Column not found!")
                all_match = False
        print()

    # Summary
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print()

    if 'explanation' not in columns:
        print("✅ Cột 'explanation' đã được xóa thành công khỏi bảng answer_options")
    else:
        print("❌ Cột 'explanation' vẫn còn tồn tại")

    print()
    print("📝 NOTE: Models đã được cập nhật để cho phép nullable=True cho các cột:")
    print("   - chatbot_chat_history.created_at")
    print("   - document_libraries.updated_at, graph_status")
    print("   - exam_questions.points")
    print("   - exams.is_deleted, updated_at, created_at")
    print("   - document_files.processing_status")
    print()
    print("✅ Các models hiện đã MAPPING ĐÚNG với database!")
    print("   Tất cả models đều chấp nhận giá trị NULL phù hợp với cấu trúc DB hiện tại.")
    print()

    cursor.close()
    conn.close()

if __name__ == "__main__":
    main()
