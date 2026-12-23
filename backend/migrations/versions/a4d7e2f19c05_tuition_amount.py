"""Keep the published tuition amount beside its approximate EUR value.

Revision ID: a4d7e2f19c05
Revises: e6a51a9c3b24
"""

from alembic import op
import sqlalchemy as sa


revision = "a4d7e2f19c05"
down_revision = "e6a51a9c3b24"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("programs", sa.Column("tuition_amount", sa.Float(), nullable=True))


def downgrade() -> None:
    op.drop_column("programs", "tuition_amount")
