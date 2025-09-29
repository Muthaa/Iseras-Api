from sqlalchemy import Column, String
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship
from app.models.base import Base
import uuid

class Role(Base):
    __tablename__ = "roles"
    id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(50), unique=True, nullable=False)

    permissions = relationship("RolePermission", back_populates="role")
    users = relationship("User", back_populates="role")
