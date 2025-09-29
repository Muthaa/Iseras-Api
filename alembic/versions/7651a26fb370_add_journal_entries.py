"""add journal entries

Revision ID: 7651a26fb370
Revises: 4f8eb9aec919
Create Date: 2025-08-12 18:46:32.616439

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision: str = '7651a26fb370'
down_revision: Union[str, Sequence[str], None] = '4f8eb9aec919'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    bind = op.get_bind()
    insp = sa.inspect(bind)
    tables = insp.get_table_names()

    if 'journal_entries' not in tables:
        op.create_table(
            'journal_entries',
            sa.Column('id', mysql.CHAR(36), primary_key=True),
            sa.Column('user_id', mysql.CHAR(36),
                      sa.ForeignKey('users.id', ondelete='CASCADE'),
                      nullable=False, index=True),
            sa.Column('title', sa.String(length=200), nullable=False),
            sa.Column('content', sa.Text(), nullable=False),
            sa.Column('tags', sa.String(length=512), nullable=True),
            sa.Column('created_at', sa.DateTime(timezone=True),
                      server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
            sa.Column('updated_at', sa.DateTime(timezone=True),
                      server_default=sa.text('CURRENT_TIMESTAMP'),
                      onupdate=sa.text('CURRENT_TIMESTAMP'), nullable=False),
            mysql_engine='InnoDB',
            mysql_charset='utf8mb4',
        )
        # helpful indexes (no drops!)
        op.create_index('ix_journal_entries_created_at', 'journal_entries', ['created_at'])
        op.create_index('ix_journal_entries_user_id', 'journal_entries', ['user_id'])
        op.create_index('ix_journal_user_time', 'journal_entries', ['user_id', 'created_at'])
    else:
        # ensure indexes exist; do NOT drop anything
        existing = {ix['name'] for ix in insp.get_indexes('journal_entries')}
        if 'ix_journal_entries_created_at' not in existing:
            op.create_index('ix_journal_entries_created_at', 'journal_entries', ['created_at'])
        if 'ix_journal_entries_user_id' not in existing:
            op.create_index('ix_journal_entries_user_id', 'journal_entries', ['user_id'])
        if 'ix_journal_user_time' not in existing:
            op.create_index('ix_journal_user_time', 'journal_entries', ['user_id', 'created_at'])


def downgrade():
    op.drop_table('journal_entries')
