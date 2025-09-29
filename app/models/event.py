from sqlalchemy import Column, Integer, String, DateTime, JSON, ForeignKey
from sqlalchemy.dialects.mysql import CHAR
from app.models.base import Base

class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(CHAR(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)  # UUID FK
    type = Column(String(40), nullable=False)
    payload = Column(JSON, nullable=False)
    occurred_at = Column(DateTime)