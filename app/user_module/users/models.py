from sqlalchemy import (
    Column,
    DateTime,
    Integer,
    String
)
from sqlalchemy.orm import relationship

from db.base import Base
from db.mixins import AuditMixin


class User(AuditMixin,Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)
    password = Column(String(255))
    email = Column(String(100), unique=True, index=True)
    pincode = Column(String(10), nullable=True)
    otp = Column(String(6), nullable=True)
    otp_expires_at = Column(DateTime, nullable=True)

    user_roles = relationship(
        "UserRole",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    roles = relationship(
        "Role",
        secondary="user_roles",
        back_populates="users",
        lazy="joined"
    )

