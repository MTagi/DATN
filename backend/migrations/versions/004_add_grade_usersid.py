"""add usersid to grades

Revision ID: 004_add_grade_usersid
Revises: 003_add_exam_grade_duration
Create Date: 2026-01-10 12:00:00

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "004_add_grade_usersid"
down_revision = "003_add_exam_grade_duration"
branch_labels = None
depends_on = None


def upgrade():
    """Add usersid foreign key to grades."""
    op.add_column("grades", sa.Column("usersid", sa.String(), nullable=True))
    op.create_foreign_key(
        "fk_grades_usersid_users",
        "grades",
        "users",
        ["usersid"],
        ["id"],
    )
    op.create_index(op.f("ix_grades_usersid"), "grades", ["usersid"], unique=False)


def downgrade():
    """Remove usersid foreign key from grades."""
    op.drop_index(op.f("ix_grades_usersid"), table_name="grades")
    op.drop_constraint("fk_grades_usersid_users", "grades", type_="foreignkey")
    op.drop_column("grades", "usersid")
