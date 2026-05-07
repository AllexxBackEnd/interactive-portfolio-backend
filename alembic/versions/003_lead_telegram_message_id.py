"""add telegram_message_id to leads

Revision ID: 003
Revises: 002
Create Date: 2026-05-07

"""

import sqlalchemy as sa
from alembic import op

revision = "003"
down_revision = "002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("leads", sa.Column("telegram_message_id", sa.BigInteger(), nullable=True))


def downgrade() -> None:
    op.drop_column("leads", "telegram_message_id")
