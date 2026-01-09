"""change document_files.file_type to text

Revision ID: 002_document_file_type_text
Revises: 001_drop_explanation
Create Date: 2026-01-05 07:10:00

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "002_document_file_type_text"
down_revision = "001_drop_explanation"
branch_labels = None
depends_on = None


def upgrade():
    """Expand document_files.file_type to TEXT for long MIME types."""
    op.alter_column(
        "document_files",
        "file_type",
        existing_type=sa.String(length=50),
        type_=sa.Text(),
        existing_nullable=False,
    )


def downgrade():
    """Revert document_files.file_type back to VARCHAR(50)."""
    op.alter_column(
        "document_files",
        "file_type",
        existing_type=sa.Text(),
        type_=sa.String(length=50),
        existing_nullable=False,
    )
