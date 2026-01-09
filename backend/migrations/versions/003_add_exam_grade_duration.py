"""add grade and duration fields to exams

Revision ID: 003_add_exam_grade_duration
Revises: 002_document_file_type_text
Create Date: 2026-01-06 08:45:00

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "003_add_exam_grade_duration"
down_revision = "002_document_file_type_text"
branch_labels = None
depends_on = None


def upgrade():
    """Add optional grade and duration fields to exams."""
    op.add_column("exams", sa.Column("grade_id", sa.String(length=36), nullable=True))
    op.add_column("exams", sa.Column("grade_level", sa.Integer(), nullable=True))
    op.add_column("exams", sa.Column("duration", sa.Integer(), nullable=True))
    op.create_foreign_key(
        "fk_exams_grade_id_grades",
        "exams",
        "grades",
        ["grade_id"],
        ["id"],
    )


def downgrade():
    """Remove grade and duration fields from exams."""
    op.drop_constraint("fk_exams_grade_id_grades", "exams", type_="foreignkey")
    op.drop_column("exams", "duration")
    op.drop_column("exams", "grade_level")
    op.drop_column("exams", "grade_id")
