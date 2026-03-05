"""persist document vectorization status

Revision ID: 5dfb72c9022d
Revises: 
Create Date: 2026-02-24 20:04:29.904762
"""
from __future__ import annotations

from typing import Sequence

from alembic import op
import sqlalchemy as sa
import sqlmodel


# revision identifiers, used by Alembic.
revision: str = '5dfb72c9022d'
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Apply migration changes."""
    # Add with server default so existing rows are valid.
    op.add_column(
        "documents",
        sa.Column(
            "vectorization_status",
            sqlmodel.sql.sqltypes.AutoString(length=32),
            nullable=False,
            server_default="not_applicable",
        ),
    )

    # Backfill any existing NULLs (safety).
    op.execute(
        "UPDATE documents SET vectorization_status='not_applicable' "
        "WHERE vectorization_status IS NULL"
    )

    # Remove default so app controls value going forward.
    op.alter_column("documents", "vectorization_status", server_default=None)


def downgrade() -> None:
    """Revert migration changes."""
    op.drop_column("documents", "vectorization_status")
