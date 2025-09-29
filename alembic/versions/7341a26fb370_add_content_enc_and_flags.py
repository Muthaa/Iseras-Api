from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision = "7341a26fb370"  # keep your file's revision id
down_revision = "7651a26fb370"  # previous revision id
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    insp = sa.inspect(bind)

    # --- Columns ---
    cols = {c["name"] for c in insp.get_columns("journal_entries")}

    # 1) content_enc (nullable first)
    if "content_enc" not in cols:
        op.add_column("journal_entries", sa.Column("content_enc", sa.Text(), nullable=True))

    # 2) backfill from legacy 'content' if it exists
    if "content" in cols:
        op.execute("UPDATE journal_entries SET content_enc = content WHERE content_enc IS NULL")

    # 3) make NOT NULL going forward
    op.alter_column(
        "journal_entries",
        "content_enc",
        existing_type=sa.Text(),
        nullable=False,
        existing_nullable=True,
    )

    # 4) soft delete flag
    if "is_active" not in cols:
        # Use TINYINT(1) for mysql boolean
        op.add_column(
            "journal_entries",
            sa.Column("is_active", mysql.TINYINT(1), nullable=False, server_default=sa.text("1")),
        )
        # Optional: add index
        existing_indexes = {ix["name"] for ix in insp.get_indexes("journal_entries")}
        if "ix_journal_entries_is_active" not in existing_indexes:
            op.create_index("ix_journal_entries_is_active", "journal_entries", ["is_active"])

    # --- FULLTEXT index ---
    # We want FULLTEXT(title, content_enc). Recreate if old one points to `content`.
    existing_indexes = {ix["name"]: ix for ix in insp.get_indexes("journal_entries")}
    if "ft_journal_all" in existing_indexes:
        try:
            op.drop_index("ft_journal_all", table_name="journal_entries")
        except Exception:
            pass

    # Create FULLTEXT on (title, content_enc)
    # Alembic: use mysql_prefix='FULLTEXT' to create a FULLTEXT index
    op.create_index(
        "ft_journal_all",
        "journal_entries",
        ["title", "content_enc"],
        mysql_prefix="FULLTEXT",
    )


def downgrade():
    # Recreate legacy FULLTEXT on (title, content) if needed
    bind = op.get_bind()
    insp = sa.inspect(bind)
    cols = {c["name"] for c in insp.get_columns("journal_entries")}
    existing_indexes = {ix["name"] for ix in insp.get_indexes("journal_entries")}

    if "ft_journal_all" in existing_indexes:
        try:
            op.drop_index("ft_journal_all", table_name="journal_entries")
        except Exception:
            pass

    if "content" in cols:
        op.create_index(
            "ft_journal_all",
            "journal_entries",
            ["title", "content"],
            mysql_prefix="FULLTEXT",
        )

    # We’ll keep content_enc and is_active for safety in downgrade.
    # (You can drop them here if you truly need to.)
