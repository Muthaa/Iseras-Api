from sqlalchemy import Column, ForeignKey
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship
from app.models.base import Base
import uuid

class RolePermission(Base):
    __tablename__ = "role_permissions"
    id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    role_id = Column(CHAR(36), ForeignKey("roles.id"))
    permission_id = Column(CHAR(36), ForeignKey("permissions.id"))

    role = relationship("Role", back_populates="permissions")
    permission = relationship("Permission", back_populates="roles")
