"""
Script to inspect PostgreSQL database schema and compare with SQLAlchemy models
"""
import psycopg2
from psycopg2.extras import RealDictCursor
import json
from collections import defaultdict

# Database connection
DATABASE_URL = "postgresql://postgres:postgres@localhost:1805/testbank"

def get_all_tables(cursor):
    """Get all table names from the database"""
    cursor.execute("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
        AND table_type = 'BASE TABLE'
        ORDER BY table_name;
    """)
    return [row['table_name'] for row in cursor.fetchall()]

def get_table_columns(cursor, table_name):
    """Get all columns for a specific table"""
    cursor.execute("""
        SELECT
            column_name,
            data_type,
            character_maximum_length,
            is_nullable,
            column_default,
            udt_name
        FROM information_schema.columns
        WHERE table_schema = 'public'
        AND table_name = %s
        ORDER BY ordinal_position;
    """, (table_name,))
    return cursor.fetchall()

def get_table_constraints(cursor, table_name):
    """Get all constraints for a specific table"""
    cursor.execute("""
        SELECT
            tc.constraint_name,
            tc.constraint_type,
            kcu.column_name,
            ccu.table_name AS foreign_table_name,
            ccu.column_name AS foreign_column_name
        FROM information_schema.table_constraints AS tc
        LEFT JOIN information_schema.key_column_usage AS kcu
            ON tc.constraint_name = kcu.constraint_name
            AND tc.table_schema = kcu.table_schema
        LEFT JOIN information_schema.constraint_column_usage AS ccu
            ON ccu.constraint_name = tc.constraint_name
            AND ccu.table_schema = tc.table_schema
        WHERE tc.table_schema = 'public'
        AND tc.table_name = %s;
    """, (table_name,))
    return cursor.fetchall()

def get_table_indexes(cursor, table_name):
    """Get all indexes for a specific table"""
    cursor.execute("""
        SELECT
            indexname,
            indexdef
        FROM pg_indexes
        WHERE schemaname = 'public'
        AND tablename = %s;
    """, (table_name,))
    return cursor.fetchall()

def main():
    # Connect to database
    conn = psycopg2.connect(DATABASE_URL)
    cursor = conn.cursor(cursor_factory=RealDictCursor)

    # Get all tables
    tables = get_all_tables(cursor)

    print(f"Found {len(tables)} tables in the database:")
    print("=" * 80)

    schema_info = {}

    for table_name in tables:
        print(f"\nTable: {table_name}")
        print("-" * 80)

        # Get columns
        columns = get_table_columns(cursor, table_name)
        print(f"Columns ({len(columns)}):")

        table_data = {
            'columns': [],
            'constraints': [],
            'indexes': []
        }

        for col in columns:
            col_info = {
                'name': col['column_name'],
                'type': col['data_type'],
                'udt_name': col['udt_name'],
                'max_length': col['character_maximum_length'],
                'nullable': col['is_nullable'] == 'YES',
                'default': col['column_default']
            }
            table_data['columns'].append(col_info)

            nullable_str = "NULL" if col['is_nullable'] == 'YES' else "NOT NULL"
            length_str = f"({col['character_maximum_length']})" if col['character_maximum_length'] else ""
            default_str = f" DEFAULT {col['column_default']}" if col['column_default'] else ""

            print(f"  - {col['column_name']}: {col['data_type']}{length_str} {nullable_str}{default_str}")

        # Get constraints
        constraints = get_table_constraints(cursor, table_name)
        if constraints:
            print(f"\nConstraints ({len(constraints)}):")
            for constraint in constraints:
                table_data['constraints'].append(dict(constraint))
                if constraint['constraint_type'] == 'PRIMARY KEY':
                    print(f"  - PRIMARY KEY: {constraint['column_name']}")
                elif constraint['constraint_type'] == 'FOREIGN KEY':
                    print(f"  - FOREIGN KEY: {constraint['column_name']} -> {constraint['foreign_table_name']}.{constraint['foreign_column_name']}")
                elif constraint['constraint_type'] == 'UNIQUE':
                    print(f"  - UNIQUE: {constraint['column_name']}")

        # Get indexes
        indexes = get_table_indexes(cursor, table_name)
        if indexes:
            print(f"\nIndexes ({len(indexes)}):")
            for idx in indexes:
                table_data['indexes'].append(dict(idx))
                print(f"  - {idx['indexname']}")

        schema_info[table_name] = table_data
        print()

    # Save to JSON file for further processing
    with open('/home/mtagi/Thang/DATN_clean_version/backend/db_schema_actual.json', 'w') as f:
        json.dump(schema_info, f, indent=2, default=str)

    print(f"\n{'=' * 80}")
    print(f"Schema information saved to db_schema_actual.json")

    cursor.close()
    conn.close()

if __name__ == "__main__":
    main()
