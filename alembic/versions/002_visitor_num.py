"""add visitor_num to chat_sessions

Revision ID: 002
Revises: 001
Create Date: 2026-05-06

"""

import sqlalchemy as sa
from alembic import op

revision = "002"
down_revision = "001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("chat_sessions", sa.Column("visitor_num", sa.Integer(), nullable=True))


def downgrade() -> None:
    op.drop_column("chat_sessions", "visitor_num")
