from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean
)
from sqlalchemy.orm import relationship

from db.base import Base
from db.mixins import AuditMixin


class Role(AuditMixin,Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True)
    description = Column(String(255), nullable=True)
    status = Column(Boolean)

    user_roles = relationship(
        "UserRole",
        back_populates="role",
        cascade="all, delete-orphan"
    )

    users = relationship(
        "User",
        secondary="user_roles",
        viewonly=True
    )