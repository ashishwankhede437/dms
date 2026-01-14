from sqlalchemy import Column, ForeignKey
from sqlalchemy.orm import relationship

from db.base import Base
from db.mixins import AuditMixin

class UserRole(AuditMixin, Base):
    __tablename__ = "user_roles"

    user_id = Column(ForeignKey("users.id"), primary_key=True)
    role_id = Column(ForeignKey("roles.id"), primary_key=True)

    user = relationship("User", back_populates="user_roles")
    role = relationship("Role", back_populates="user_roles")
