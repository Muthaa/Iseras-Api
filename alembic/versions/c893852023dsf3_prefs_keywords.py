from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

revision = "prefs_keywords"
down_revision = "7341a26fb370"  # set to your last applied revision
branch_labels = None
depends_on = None

def upgrade():
    bind = op.get_bind()
    insp = sa.inspect(bind)

    # user_preferences table
    if "user_preferences" not in insp.get_table_names():
        op.create_table(
            "user_preferences",
            sa.Column("id", mysql.CHAR(36), primary_key=True),
            sa.Column("user_id", mysql.CHAR(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("mood_scale_max", sa.Integer(), nullable=False, server_default="5"),
            sa.Column("timezone", sa.String(64), nullable=True),
            sa.Column("reminders_enabled", mysql.TINYINT(1), nullable=False, server_default="0"),
            sa.Column("reminder_time", sa.Time(), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), onupdate=sa.text("CURRENT_TIMESTAMP"), nullable=False),
            mysql_engine="InnoDB", mysql_charset="utf8mb4",
        )
        op.create_index("ix_user_preferences_user_id", "user_preferences", ["user_id"], unique=True)

    # journal_entries.keywords
    cols = {c["name"] for c in insp.get_columns("journal_entries")}
    if "keywords" not in cols:
        op.add_column("journal_entries", sa.Column("keywords", sa.String(512), nullable=True))
        op.create_index("ix_journal_entries_keywords", "journal_entries", ["keywords"])

    # FULLTEXT(title, keywords)
    existing = {ix["name"] for ix in insp.get_indexes("journal_entries")}
    if "ft_journal_tk" in existing:
        try:
            op.drop_index("ft_journal_tk", table_name="journal_entries")
        except Exception:
            pass
    op.create_index("ft_journal_tk", "journal_entries", ["title", "keywords"], mysql_prefix="FULLTEXT")

def downgrade():
    # keep it simple: drop new FT index and keywords column
    try:
        op.drop_index("ft_journal_tk", table_name="journal_entries")
    except Exception:
        pass
    try:
        op.drop_index("ix_journal_entries_keywords", table_name="journal_entries")
    except Exception:
        pass
    try:
        op.drop_column("journal_entries", "keywords")
    except Exception:
        pass

    # optionally drop preferences table (usually not needed)
    try:
        op.drop_table("user_preferences")
    except Exception:
        pass
