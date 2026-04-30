"""Add superadmin to user_roles enum

Revision ID: c3a1f5e8d9b2
Revises: 6b570eb1bd4a
Create Date: 2026-04-30 23:50:00.000000

"""
from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = 'c3a1f5e8d9b2'
down_revision: Union[str, None] = '6b570eb1bd4a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add 'superadmin' value to the existing user_roles enum
    op.execute("ALTER TYPE user_roles ADD VALUE IF NOT EXISTS 'superadmin'")


def downgrade() -> None:
    # PostgreSQL does not support removing enum values directly.
    # To fully downgrade, you would need to recreate the enum type.
    # This is intentionally left as a no-op for safety.
    pass
