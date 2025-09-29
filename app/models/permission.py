from sqlalchemy import Column, String
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship
from app.models.base import Base
import uuid

class Permission(Base):
    __tablename__ = "permissions"
    id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), unique=True, nullable=False)

    roles = relationship("RolePermission", back_populates="permission")

def get_user_permissions(user) -> list[str]:
    if not user.role or not user.role.permissions:
        return []
    return [p.permission.name for p in user.role.permissions]
