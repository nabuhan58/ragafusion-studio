"""add generated prompts table

Revision ID: 3f9a1c7e2b04
Revises:
Create Date: 2026-12-20 06:55:00

Hand-written app revision (a hex id naming no capability branch): autogenerate needs a live
Postgres, which local development may not have. The schema mirrors db/models/prompt.py.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "3f9a1c7e2b04"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "generated_prompts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("favorite", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("fields", sa.JSON(), nullable=False),
        sa.Column("short_prompt", sa.Text(), nullable=False),
        sa.Column("enhanced_prompt", sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("generated_prompts")
