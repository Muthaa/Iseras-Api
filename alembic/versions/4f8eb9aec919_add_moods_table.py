"""add moods table

Revision ID: 4f8eb9aec919
Revises: 59c4dc4bed0b
Create Date: 2025-08-12 18:24:56.084267

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision: str = '4f8eb9aec919'
down_revision: Union[str, Sequence[str], None] = '59c4dc4bed0b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    bind = op.get_bind()
    insp = sa.inspect(bind)
    tables = insp.get_table_names()

    if 'moods' not in tables:
        # Create table
        op.create_table(
            'moods',
            sa.Column('id', mysql.CHAR(36), primary_key=True),
            sa.Column('user_id', mysql.CHAR(36), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True),
            sa.Column('mood_level', sa.Integer(), nullable=False),
            sa.Column('note', sa.Text(), nullable=True),
            sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=False),
            mysql_engine='InnoDB',
            mysql_charset='utf8mb4',
        )

        # Create helpful indexes (do NOT drop anything here)
        op.create_index('ix_moods_created_at', 'moods', ['created_at'])
        op.create_index('ix_moods_user_id', 'moods', ['user_id'])
        # Optional composite index for faster filtering by user + time
        op.create_index('ix_moods_user_time', 'moods', ['user_id', 'created_at'])
    else:
        # Table exists already — ensure indexes exist (no drops!)
        existing_indexes = {ix['name'] for ix in insp.get_indexes('moods')}
        if 'ix_moods_created_at' not in existing_indexes:
            op.create_index('ix_moods_created_at', 'moods', ['created_at'])
        if 'ix_moods_user_id' not in existing_indexes:
            op.create_index('ix_moods_user_id', 'moods', ['user_id'])
        if 'ix_moods_user_time' not in existing_indexes:
            op.create_index('ix_moods_user_time', 'moods', ['user_id', 'created_at'])


def downgrade():
    # Safe drop (MySQL will cascade/drop indexes automatically with the table)
    op.drop_table('moods')

