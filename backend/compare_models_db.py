"""
Compare SQLAlchemy Models with Actual Database Schema
Generates a comprehensive report of differences
"""
import json
from datetime import datetime
from collections import defaultdict

# Model definitions from the code
MODELS_DEFINITION = {
    "users": {
        "columns": {
            "id": {"type": "String", "nullable": False, "pk": True},
            "email": {"type": "String(255)", "nullable": False, "unique": True, "indexed": True},
            "name": {"type": "String(255)", "nullable": False},
            "google_id": {"type": "String(255)", "nullable": True, "unique": True, "indexed": True},
            "password": {"type": "String(255)", "nullable": True},
            "avatar_url": {"type": "String(500)", "nullable": True},
            "role": {"type": "Enum(UserRole)", "nullable": True},
            "school": {"type": "String(255)", "nullable": True},
            "description": {"type": "Text", "nullable": True},
            "rolesid": {"type": "Integer", "nullable": True, "fk": "roles.id"},
            "created_at": {"type": "DateTime", "nullable": False, "default": "CURRENT_TIMESTAMP"}
        },
        "relationships": ["role_ref -> Role"]
    },
    "roles": {
        "columns": {
            "id": {"type": "Integer", "nullable": False, "pk": True, "autoincrement": True},
            "role_name": {"type": "String(50)", "nullable": False},
            "description": {"type": "Text", "nullable": True}
        },
        "relationships": ["users -> User"]
    },
    "refresh_tokens": {
        "columns": {
            "id": {"type": "String", "nullable": False, "pk": True},
            "user_id": {"type": "String", "nullable": False, "fk": "users.id"},
            "token": {"type": "String(255)", "nullable": False, "unique": True, "indexed": True},
            "revoked": {"type": "Boolean", "nullable": False, "default": False},
            "expires_at": {"type": "DateTime", "nullable": False},
            "created_at": {"type": "DateTime", "nullable": False, "default": "CURRENT_TIMESTAMP"}
        }
    },
    "password_reset_tokens": {
        "columns": {
            "id": {"type": "String", "nullable": False, "pk": True},
            "user_id": {"type": "String", "nullable": False, "fk": "users.id"},
            "token": {"type": "String(255)", "nullable": False, "unique": True, "indexed": True},
            "expires_at": {"type": "DateTime", "nullable": False},
            "used_at": {"type": "DateTime", "nullable": True},
            "created_at": {"type": "DateTime", "nullable": False, "default": "CURRENT_TIMESTAMP"}
        }
    },
    "questions": {
        "columns": {
            "id": {"type": "String", "nullable": False, "pk": True, "default": "generate_uuid"},
            "content": {"type": "Text", "nullable": False},
            "topicsid": {"type": "String", "nullable": False, "fk": "topics.id", "mapped_as": "topic_id"},
            "difficulty": {"type": "String(50)", "nullable": True, "mapped_as": "bloom_level"},
            "question_type": {"type": "String(50)", "nullable": True, "default": "single_choice", "mapped_as": "type"},
            "images": {"type": "Text", "nullable": True},
            "embedding": {"type": "Text", "nullable": True},
            "description": {"type": "Text", "nullable": True},
            "created_by": {"type": "String", "nullable": True, "fk": "users.id"},
            "is_deleted": {"type": "Boolean", "nullable": False, "default": False},
            "created_at": {"type": "DateTime", "nullable": False, "default": "datetime.utcnow"},
            "updated_at": {"type": "DateTime", "nullable": False, "default": "datetime.utcnow"}
        },
        "relationships": ["answers -> AnswerOption", "topic_ref -> Topic"]
    },
    "answer_options": {
        "columns": {
            "id": {"type": "String(36)", "nullable": False, "pk": True, "default": "generate_uuid"},
            "question_id": {"type": "String", "nullable": False, "fk": "questions.id"},
            "content": {"type": "Text", "nullable": False},
            "is_correct": {"type": "Boolean", "nullable": False, "default": False},
            "description": {"type": "Text", "nullable": True}
        },
        "relationships": ["question -> Question"]
    },
    "exams": {
        "columns": {
            "id": {"type": "String", "nullable": False, "pk": True, "default": "generate_uuid"},
            "teacher_id": {"type": "String", "nullable": False, "fk": "users.id"},
            "subject_id": {"type": "String", "nullable": False, "fk": "subjects.id"},
            "title": {"type": "String(255)", "nullable": False},
            "description": {"type": "Text", "nullable": True},
            "is_deleted": {"type": "Boolean", "nullable": False, "default": False},
            "created_at": {"type": "DateTime", "nullable": False, "default": "datetime.utcnow"},
            "updated_at": {"type": "DateTime", "nullable": False, "default": "datetime.utcnow"}
        },
        "relationships": ["teacher -> User", "subject_rel -> Subject", "exam_questions -> ExamQuestion"]
    },
    "exam_questions": {
        "columns": {
            "id": {"type": "String(36)", "nullable": False, "pk": True, "default": "generate_uuid"},
            "exam_id": {"type": "String", "nullable": False, "fk": "exams.id"},
            "question_id": {"type": "String", "nullable": False, "fk": "questions.id"},
            "display_order": {"type": "Integer", "nullable": False},
            "points": {"type": "Float", "nullable": False, "default": 1.0}
        },
        "relationships": ["exam -> Exam", "question -> Question"]
    },
    "subjects": {
        "columns": {
            "id": {"type": "String", "nullable": False, "pk": True},
            "name": {"type": "String(255)", "nullable": False},
            "description": {"type": "Text", "nullable": True},
            "is_deleted": {"type": "Boolean", "nullable": False, "default": False},
            "usersid": {"type": "String", "nullable": True, "fk": "users.id"}
        },
        "relationships": ["topics -> Topic"]
    },
    "grades": {
        "columns": {
            "id": {"type": "String(36)", "nullable": False, "pk": True},
            "name": {"type": "String(50)", "nullable": False},
            "description": {"type": "Text", "nullable": True}
        }
    },
    "topics": {
        "columns": {
            "id": {"type": "String", "nullable": False, "pk": True},
            "name": {"type": "String(255)", "nullable": False},
            "description": {"type": "Text", "nullable": True},
            "subject_id": {"type": "String", "nullable": False, "fk": "subjects.id"},
            "grade_id": {"type": "String(36)", "nullable": False, "fk": "grades.id"},
            "is_deleted": {"type": "Boolean", "nullable": False, "default": False}
        },
        "relationships": ["subject -> Subject"]
    },
    "document_libraries": {
        "columns": {
            "id": {"type": "String", "nullable": False, "pk": True, "default": "generate_uuid"},
            "teacher_id": {"type": "String", "nullable": False, "fk": "users.id"},
            "name": {"type": "String(255)", "nullable": False},
            "description": {"type": "Text", "nullable": True},
            "usersid": {"type": "String", "nullable": True, "fk": "users.id"},
            "graph_status": {"type": "String(50)", "nullable": False, "default": "pending"},
            "graph_error": {"type": "Text", "nullable": True},
            "created_at": {"type": "DateTime", "nullable": False, "default": "datetime.utcnow"},
            "updated_at": {"type": "DateTime", "nullable": False, "default": "datetime.utcnow"}
        },
        "relationships": ["teacher -> User", "files -> DocumentFile"]
    },
    "document_files": {
        "columns": {
            "id": {"type": "String", "nullable": False, "pk": True, "default": "generate_uuid"},
            "library_id": {"type": "String", "nullable": False, "fk": "document_libraries.id"},
            "file_name": {"type": "String(255)", "nullable": False},
            "file_type": {"type": "String(100)", "nullable": False},
            "file_url": {"type": "String(500)", "nullable": False},
            "file_size": {"type": "BigInteger", "nullable": False, "default": 0},
            "description": {"type": "Text", "nullable": True},
            "processing_status": {"type": "String(50)", "nullable": False, "default": "pending"},
            "processing_error": {"type": "Text", "nullable": True},
            "created_at": {"type": "DateTime", "nullable": False, "default": "datetime.utcnow"}
        },
        "relationships": ["library -> DocumentLibrary"]
    },
    "chatbot_chat_history": {
        "columns": {
            "id": {"type": "String", "nullable": False, "pk": True},
            "user_id": {"type": "String", "nullable": False, "fk": "users.id"},
            "role": {"type": "String(20)", "nullable": False},
            "message": {"type": "Text", "nullable": False},
            "created_at": {"type": "DateTime", "nullable": False, "default": "datetime.utcnow"}
        },
        "relationships": ["user -> User"]
    }
}


def normalize_type(db_type, udt_name, max_length):
    """Normalize database type to comparable format"""
    if db_type == "character varying":
        if max_length:
            return f"String({max_length})"
        return "String"
    elif db_type == "text":
        return "Text"
    elif db_type == "integer":
        return "Integer"
    elif db_type == "boolean":
        return "Boolean"
    elif db_type == "timestamp without time zone":
        return "DateTime"
    elif db_type == "real":
        return "Float"
    elif db_type == "bigint":
        return "BigInteger"
    elif db_type == "USER-DEFINED":
        return f"Enum({udt_name})"
    return db_type


def compare_schemas():
    """Compare model definitions with actual database schema"""

    # Load actual database schema
    with open('/home/mtagi/Thang/DATN_clean_version/backend/db_schema_actual.json', 'r') as f:
        db_schema = json.load(f)

    issues = {
        "missing_tables": [],
        "extra_tables": [],
        "column_mismatches": defaultdict(list),
        "missing_columns": defaultdict(list),
        "extra_columns": defaultdict(list),
        "type_mismatches": defaultdict(list),
        "nullability_mismatches": defaultdict(list),
        "constraint_issues": defaultdict(list),
        "missing_indexes": defaultdict(list)
    }

    # Check for missing or extra tables
    model_tables = set(MODELS_DEFINITION.keys())
    db_tables = set(db_schema.keys()) - {'alembic_version'}  # Exclude alembic_version

    issues["missing_tables"] = list(db_tables - model_tables)
    issues["extra_tables"] = list(model_tables - db_tables)

    # Compare columns for each table
    for table_name in model_tables & db_tables:
        model_cols = MODELS_DEFINITION[table_name]["columns"]
        db_cols = {col['name']: col for col in db_schema[table_name]['columns']}

        model_col_names = set(model_cols.keys())
        db_col_names = set(db_cols.keys())

        # Check for missing columns (in DB but not in model)
        missing = db_col_names - model_col_names
        if missing:
            issues["missing_columns"][table_name].extend(list(missing))

        # Check for extra columns (in model but not in DB)
        extra = model_col_names - db_col_names
        if extra:
            issues["extra_columns"][table_name].extend(list(extra))

        # Compare column details for matching columns
        for col_name in model_col_names & db_col_names:
            model_col = model_cols[col_name]
            db_col = db_cols[col_name]

            # Normalize and compare types
            db_type = normalize_type(db_col['type'], db_col['udt_name'], db_col['max_length'])
            model_type = model_col['type']

            # Type comparison (allowing some flexibility)
            if not types_compatible(model_type, db_type):
                issues["type_mismatches"][table_name].append({
                    "column": col_name,
                    "model_type": model_type,
                    "db_type": db_type
                })

            # Nullability comparison
            model_nullable = model_col.get('nullable', True)
            db_nullable = db_col['nullable']

            if model_nullable != db_nullable:
                issues["nullability_mismatches"][table_name].append({
                    "column": col_name,
                    "model_nullable": model_nullable,
                    "db_nullable": db_nullable
                })

    return issues


def types_compatible(model_type, db_type):
    """Check if model type and DB type are compatible"""
    # Remove parentheses and content for comparison
    model_base = model_type.split('(')[0]
    db_base = db_type.split('(')[0]

    # Direct match
    if model_type == db_type:
        return True

    # Base type match
    if model_base == db_base:
        return True

    # String variations
    if model_base == "String" and db_base == "String":
        return True

    # Enum types
    if model_base == "Enum" and db_base == "Enum":
        return True

    # Float vs real
    if (model_base == "Float" and db_base == "Float") or \
       (model_type == "Float" and db_type == "Float"):
        return True

    # Integer variations
    if model_base in ["Integer", "BigInteger"] and db_base in ["Integer", "BigInteger"]:
        return True

    return False


def generate_report(issues):
    """Generate a comprehensive comparison report"""

    report_lines = []
    report_lines.append("=" * 100)
    report_lines.append("BÁO CÁO SO SÁNH MODELS VÀ DATABASE")
    report_lines.append(f"Ngày tạo: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_lines.append("=" * 100)
    report_lines.append("")

    # Summary
    report_lines.append("## TÓM TẮT")
    report_lines.append("-" * 100)

    total_issues = sum([
        len(issues["missing_tables"]),
        len(issues["extra_tables"]),
        sum(len(v) for v in issues["column_mismatches"].values()),
        sum(len(v) for v in issues["missing_columns"].values()),
        sum(len(v) for v in issues["extra_columns"].values()),
        sum(len(v) for v in issues["type_mismatches"].values()),
        sum(len(v) for v in issues["nullability_mismatches"].values())
    ])

    if total_issues == 0:
        report_lines.append("✅ MODELS VÀ DATABASE MAPPING 100% CHÍNH XÁC!")
        report_lines.append("")
    else:
        report_lines.append(f"⚠️  Tìm thấy {total_issues} vấn đề cần xem xét:")
        report_lines.append("")
        report_lines.append(f"  - Bảng thiếu trong models: {len(issues['missing_tables'])}")
        report_lines.append(f"  - Bảng thừa trong models: {len(issues['extra_tables'])}")
        report_lines.append(f"  - Cột thiếu: {sum(len(v) for v in issues['missing_columns'].values())}")
        report_lines.append(f"  - Cột thừa: {sum(len(v) for v in issues['extra_columns'].values())}")
        report_lines.append(f"  - Kiểu dữ liệu không khớp: {sum(len(v) for v in issues['type_mismatches'].values())}")
        report_lines.append(f"  - Nullable không khớp: {sum(len(v) for v in issues['nullability_mismatches'].values())}")
        report_lines.append("")

    # Detailed issues
    if issues["missing_tables"]:
        report_lines.append("")
        report_lines.append("## 1. BẢNG THIẾU TRONG MODELS")
        report_lines.append("-" * 100)
        report_lines.append("Các bảng tồn tại trong database nhưng KHÔNG có model tương ứng:")
        report_lines.append("")
        for table in issues["missing_tables"]:
            report_lines.append(f"  ❌ {table}")
        report_lines.append("")
        report_lines.append("⚠️  Khuyến nghị: Tạo model cho các bảng này hoặc xóa chúng khỏi database nếu không cần thiết.")
        report_lines.append("")

    if issues["extra_tables"]:
        report_lines.append("")
        report_lines.append("## 2. BẢNG THỪA TRONG MODELS")
        report_lines.append("-" * 100)
        report_lines.append("Các bảng có model nhưng KHÔNG tồn tại trong database:")
        report_lines.append("")
        for table in issues["extra_tables"]:
            report_lines.append(f"  ❌ {table}")
        report_lines.append("")
        report_lines.append("⚠️  Khuyến nghị: Chạy migration để tạo các bảng này hoặc xóa model nếu không còn sử dụng.")
        report_lines.append("")

    if any(issues["missing_columns"].values()):
        report_lines.append("")
        report_lines.append("## 3. CỘT THIẾU TRONG MODELS")
        report_lines.append("-" * 100)
        report_lines.append("Các cột tồn tại trong database nhưng KHÔNG có trong model:")
        report_lines.append("")
        for table, columns in issues["missing_columns"].items():
            if columns:
                report_lines.append(f"  Bảng: {table}")
                for col in columns:
                    report_lines.append(f"    ❌ {col}")
                report_lines.append("")
        report_lines.append("⚠️  Khuyến nghị: Thêm các cột này vào model hoặc xóa khỏi database nếu không cần.")
        report_lines.append("")

    if any(issues["extra_columns"].values()):
        report_lines.append("")
        report_lines.append("## 4. CỘT THỪA TRONG MODELS")
        report_lines.append("-" * 100)
        report_lines.append("Các cột có trong model nhưng KHÔNG tồn tại trong database:")
        report_lines.append("")
        for table, columns in issues["extra_columns"].items():
            if columns:
                report_lines.append(f"  Bảng: {table}")
                for col in columns:
                    report_lines.append(f"    ❌ {col}")
                report_lines.append("")
        report_lines.append("⚠️  Khuyến nghị: Chạy migration để thêm cột hoặc xóa khỏi model nếu không cần.")
        report_lines.append("")

    if any(issues["type_mismatches"].values()):
        report_lines.append("")
        report_lines.append("## 5. KIỂU DỮ LIỆU KHÔNG KHỚP")
        report_lines.append("-" * 100)
        report_lines.append("Các cột có kiểu dữ liệu khác nhau giữa model và database:")
        report_lines.append("")
        for table, mismatches in issues["type_mismatches"].items():
            if mismatches:
                report_lines.append(f"  Bảng: {table}")
                for mismatch in mismatches:
                    report_lines.append(f"    ⚠️  {mismatch['column']}")
                    report_lines.append(f"        Model:    {mismatch['model_type']}")
                    report_lines.append(f"        Database: {mismatch['db_type']}")
                report_lines.append("")
        report_lines.append("⚠️  Khuyến nghị: Đồng bộ kiểu dữ liệu giữa model và database.")
        report_lines.append("")

    if any(issues["nullability_mismatches"].values()):
        report_lines.append("")
        report_lines.append("## 6. NULLABLE KHÔNG KHỚP")
        report_lines.append("-" * 100)
        report_lines.append("Các cột có cấu hình nullable khác nhau:")
        report_lines.append("")
        for table, mismatches in issues["nullability_mismatches"].items():
            if mismatches:
                report_lines.append(f"  Bảng: {table}")
                for mismatch in mismatches:
                    report_lines.append(f"    ⚠️  {mismatch['column']}")
                    report_lines.append(f"        Model nullable:    {mismatch['model_nullable']}")
                    report_lines.append(f"        Database nullable: {mismatch['db_nullable']}")
                report_lines.append("")
        report_lines.append("⚠️  Khuyến nghị: Đồng bộ cấu hình nullable giữa model và database.")
        report_lines.append("")

    # Table-by-table analysis
    report_lines.append("")
    report_lines.append("=" * 100)
    report_lines.append("## PHÂN TÍCH CHI TIẾT TỪNG BẢNG")
    report_lines.append("=" * 100)
    report_lines.append("")

    # Load database schema for detailed comparison
    with open('/home/mtagi/Thang/DATN_clean_version/backend/db_schema_actual.json', 'r') as f:
        db_schema = json.load(f)

    for table_name in sorted(MODELS_DEFINITION.keys()):
        report_lines.append("")
        report_lines.append(f"### Bảng: {table_name}")
        report_lines.append("-" * 100)

        if table_name not in db_schema:
            report_lines.append("❌ Bảng này KHÔNG tồn tại trong database!")
            continue

        model_cols = MODELS_DEFINITION[table_name]["columns"]
        db_cols = {col['name']: col for col in db_schema[table_name]['columns']}

        # Show all columns comparison
        all_cols = set(model_cols.keys()) | set(db_cols.keys())

        report_lines.append("")
        report_lines.append("Danh sách cột:")
        report_lines.append("")
        report_lines.append(f"{'Tên cột':<25} {'Model Type':<25} {'DB Type':<25} {'Trạng thái':<20}")
        report_lines.append("-" * 100)

        for col_name in sorted(all_cols):
            in_model = col_name in model_cols
            in_db = col_name in db_cols

            if in_model and in_db:
                model_type = model_cols[col_name]['type']
                db_col = db_cols[col_name]
                db_type = normalize_type(db_col['type'], db_col['udt_name'], db_col['max_length'])

                if types_compatible(model_type, db_type):
                    status = "✅ Khớp"
                else:
                    status = "⚠️  Khác kiểu"

                report_lines.append(f"{col_name:<25} {model_type:<25} {db_type:<25} {status:<20}")
            elif in_model:
                model_type = model_cols[col_name]['type']
                report_lines.append(f"{col_name:<25} {model_type:<25} {'N/A':<25} {'❌ Thiếu trong DB':<20}")
            else:
                db_col = db_cols[col_name]
                db_type = normalize_type(db_col['type'], db_col['udt_name'], db_col['max_length'])
                report_lines.append(f"{col_name:<25} {'N/A':<25} {db_type:<25} {'❌ Thiếu trong Model':<20}")

        report_lines.append("")

    # Conclusions
    report_lines.append("")
    report_lines.append("=" * 100)
    report_lines.append("## KẾT LUẬN")
    report_lines.append("=" * 100)
    report_lines.append("")

    if total_issues == 0:
        report_lines.append("✅ Hệ thống models và database đã được mapping 100% chính xác.")
        report_lines.append("   Không có vấn đề nào cần xử lý.")
    else:
        report_lines.append(f"⚠️  Tìm thấy tổng cộng {total_issues} vấn đề cần xem xét và xử lý.")
        report_lines.append("")
        report_lines.append("Khuyến nghị hành động:")
        report_lines.append("1. Xem xét các bảng/cột thiếu và quyết định có cần thêm vào model không")
        report_lines.append("2. Chạy migration cho các cột/bảng thừa trong model")
        report_lines.append("3. Đồng bộ kiểu dữ liệu và cấu hình nullable")
        report_lines.append("4. Kiểm tra lại các foreign key và index")

    report_lines.append("")
    report_lines.append("=" * 100)
    report_lines.append(f"Báo cáo kết thúc - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_lines.append("=" * 100)

    return "\n".join(report_lines)


def main():
    print("Đang so sánh models với database schema...")
    issues = compare_schemas()

    print("Đang tạo báo cáo chi tiết...")
    report = generate_report(issues)

    # Save report
    report_file = '/home/mtagi/Thang/DATN_clean_version/MODEL_DATABASE_COMPARISON_REPORT.md'
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report)

    print(f"\n✅ Báo cáo đã được lưu tại: {report_file}")
    print("\nHiển thị báo cáo:")
    print(report)


if __name__ == "__main__":
    main()
