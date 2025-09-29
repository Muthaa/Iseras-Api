import uuid
from sqlalchemy import Column, String, Integer, Text, DateTime, ForeignKey, func, Index
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship
from app.models.base import Base
from sqlalchemy import Boolean

class Mood(Base):
    __tablename__ = "moods"

    id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(CHAR(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    mood_level = Column(Integer, nullable=False)  # 1..5 (or 1..10 if you prefer)
    note = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    is_active = Column(Boolean, nullable=False, server_default="1", index=True)

    user = relationship("User", backref="moods")

# Helpful composite index for filtering by user + time
Index("ix_moods_user_time", Mood.user_id, Mood.created_at)
