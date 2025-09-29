"""Add habits and events

Revision ID: 6d5545a14028
Revises: 64cde407fc87
Create Date: 2025-08-13 14:09:50.532638

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect, text
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision: str = '6d5545a14028'
down_revision: Union[str, Sequence[str], None] = '64cde407fc87'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def _has_table(bind, name):
    return inspect(bind).has_table(name)

def _has_index(bind, table, index_name):
    try:
        return index_name in [ix['name'] for ix in inspect(bind).get_indexes(table)]
    except Exception:
        return False

def upgrade():
    bind = op.get_bind()

    # events
    if not _has_table(bind, "events"):
        op.create_table(
            "events",
            sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
            sa.Column("user_id", mysql.CHAR(length=36), sa.ForeignKey("users.id", ondelete="CASCADE"), index=True),
            sa.Column("type", sa.String(40), nullable=False),
            sa.Column("payload", sa.JSON, nullable=False),
            sa.Column("occurred_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP")),
        )
    if not _has_index(bind, "events", "ix_events_user_id"):
        op.create_index("ix_events_user_id", "events", ["user_id"])

    # habit_completions
    if not _has_table(bind, "habit_completions"):
        op.create_table(
            "habit_completions",
            sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
            sa.Column("user_id", mysql.CHAR(length=36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("habit_id", sa.Integer, sa.ForeignKey("habits.id", ondelete="SET NULL")),
            sa.Column("completed_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP")),
            sa.Column("note", sa.String(240)),
        )
    if not _has_index(bind, "habit_completions", "ix_habit_completions_user_id"):
        op.create_index("ix_habit_completions_user_id", "habit_completions", ["user_id"])

    # user_habits
    if not _has_table(bind, "user_habits"):
        op.create_table(
            "user_habits",
            sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
            sa.Column("user_id", mysql.CHAR(length=36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("habit_id", sa.Integer, sa.ForeignKey("habits.id", ondelete="CASCADE"), nullable=False),
            sa.Column("assigned_for", sa.Date, nullable=False),
            sa.Column("completed", sa.Boolean, nullable=False, server_default=sa.text("0")),
            sa.Column("completed_at", sa.DateTime(timezone=True)),
            sa.Column("streak_after", sa.Integer),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP")),
            sa.UniqueConstraint("user_id", "habit_id", "assigned_for", name="uq_user_habit_day"),
        )
    if not _has_index(bind, "user_habits", "ix_user_habits_user_id"):
        op.create_index("ix_user_habits_user_id", "user_habits", ["user_id"])
    if not _has_index(bind, "user_habits", "ix_user_habits_habit_id"):
        op.create_index("ix_user_habits_habit_id", "user_habits", ["habit_id"])
    if not _has_index(bind, "user_habits", "ix_user_habits_assigned_for"):
        op.create_index("ix_user_habits_assigned_for", "user_habits", ["assigned_for"])

def downgrade():
    op.drop_index("ix_user_habits_assigned_for", table_name="user_habits")
    op.drop_index("ix_user_habits_habit_id", table_name="user_habits")
    op.drop_index("ix_user_habits_user_id", table_name="user_habits")
    op.drop_table("user_habits")

    op.drop_index("ix_habit_completions_user_id", table_name="habit_completions")
    op.drop_table("habit_completions")

    op.drop_index("ix_events_user_id", table_name="events")
    op.drop_table("events")