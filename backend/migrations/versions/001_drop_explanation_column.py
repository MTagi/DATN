"""drop explanation column from answer_options

Revision ID: 001_drop_explanation
Revises:
Create Date: 2026-01-05 01:30:00

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '001_drop_explanation'
down_revision = "000_initial_schema"
branch_labels = None
depends_on = None


def upgrade():
    """Drop explanation column from answer_options table"""
    op.drop_column('answer_options', 'explanation')


def downgrade():
    """Add explanation column back to answer_options table"""
    op.add_column('answer_options',
        sa.Column('explanation', sa.Text(), nullable=True)
    )
