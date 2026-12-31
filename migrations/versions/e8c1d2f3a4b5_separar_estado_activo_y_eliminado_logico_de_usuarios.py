"""separar estado activo y eliminado logico de usuarios

Revision ID: e8c1d2f3a4b5
Revises: d7f4a9c2e1b3
Create Date: 2026-12-30 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e8c1d2f3a4b5'
down_revision: Union[str, Sequence[str], None] = 'd7f4a9c2e1b3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
    )
    op.execute(
        """
        UPDATE users
        SET is_active = false, deleted_at = NULL
        WHERE deleted_at IS NOT NULL
        """
    )


def downgrade() -> None:
    op.execute(
        """
        UPDATE users
        SET deleted_at = NOW(), is_active = true
        WHERE is_active = false
        """
    )
    op.drop_column("users", "is_active")
