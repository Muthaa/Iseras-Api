import uuid
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, func, Index
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship
from app.models.base import Base

# status: 'draft' | 'published'
# audience: optional future use ('all','teen','adult') – keep as string for now

class Content(Base):
    __tablename__ = "contents"

    id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    author_id = Column(CHAR(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)

    title = Column(String(200), nullable=False)
    summary = Column(String(400), nullable=True)
    body = Column(Text, nullable=False)

    tags = Column(String(512), nullable=True)        # "anxiety,breathing,cbt"
    status = Column(String(20), nullable=False, default="draft")  # 'draft'|'published'
    audience = Column(String(30), nullable=True)     # optional, e.g., 'all','adult','teen'

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    author = relationship("User", backref="contents")

Index("ix_contents_status_time", Content.status, Content.created_at)
