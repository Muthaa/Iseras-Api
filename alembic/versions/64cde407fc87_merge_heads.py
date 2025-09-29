"""merge heads

Revision ID: 64cde407fc87
Revises: 6fc0c1611d30, prefs_keywords
Create Date: 2025-08-13 14:09:16.204975

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '64cde407fc87'
down_revision: Union[str, Sequence[str], None] = ('6fc0c1611d30', 'prefs_keywords')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
