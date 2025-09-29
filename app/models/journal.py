import uuid
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, func, Index
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship
from app.models.base import Base
from sqlalchemy import Boolean

class JournalEntry(Base):
    __tablename__ = "journal_entries"

    id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(CHAR(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    content_enc = Column(Text, nullable=False)
    # content = Column(Text, nullable=False)
    tags = Column(String(512), nullable=True)  # comma-separated: "gratitude,sleep,work"
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    is_active = Column(Boolean, nullable=False, server_default="1", index=True)
    keywords = Column(String(512), nullable=True, index=True)  # plain, for search

    user = relationship("User", backref="journal_entries")

# Helpful indexes
Index("ix_journal_user_time", JournalEntry.user_id, JournalEntry.created_at)
