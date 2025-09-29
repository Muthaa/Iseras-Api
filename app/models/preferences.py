import uuid
from sqlalchemy import Column, String, Integer, Boolean, Time, DateTime, ForeignKey, func, UniqueConstraint
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship
from app.models.base import Base

class UserPreferences(Base):
    __tablename__ = "user_preferences"

    id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(CHAR(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True, unique=True)

    # UX knobs
    mood_scale_max = Column(Integer, nullable=False, default=5)      # 5 or 10
    timezone = Column(String(64), nullable=True)                     # e.g. "Africa/Nairobi"

    # simple reminder window (local times)
    reminders_enabled = Column(Boolean, nullable=False, default=False)
    reminder_time = Column(Time, nullable=True)                      # e.g. 09:00

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    user = relationship("User", backref="preferences")

    __table_args__ = (UniqueConstraint('user_id', name='uq_user_preferences_user'),)
