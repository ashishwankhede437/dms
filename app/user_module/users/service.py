# File: `app/modules/users/service.py`
from typing import List, Optional
from core.logging import logger

from sqlalchemy.orm import Session

from util.app_exceptions import BadRequestException, NotFoundException
from util.hashing_util import HashingUtility
from .repository import UserRepository
from .schemas import UserCreate, UserUpdate
from . import models
from ..roles.models import Role

class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    def create_user(self, db: Session, payload: UserCreate) -> models.User:
        # prevent duplicate by email
        existing = self.repo.get_by_email(db, payload.email)
        if existing:
            raise BadRequestException(f"User with email {payload.email} already exists")
        data = payload.model_dump(exclude={"roles"})
        # hash password if present
        if "password" in data and data["password"]:
            data["password"] = HashingUtility.hash_password(data["password"])

        user = models.User(**data)
        if payload.roles:
            roles = (
                db.query(Role)
                .filter(Role.id.in_(payload.roles))
                .all()
            )

            if len(roles) != len(payload.roles):
                logger.error("One or more roles are invalid")
                raise BadRequestException("One or more roles are invalid")

            user.roles = roles
        return self.repo.create(db, user)

    def get_user(self, db: Session, user_id: int) -> Optional[models.User]:
        return self.repo.get(db, user_id)

    def list_users(self, db: Session, skip: int = 0, limit: int = 100) -> List[models.User]:
        return self.repo.list(db, skip=skip, limit=limit)

    def update_user(self, db: Session, user_id: int, payload: UserUpdate) -> models.User:
        user = self.repo.get(db, user_id)
        if not user:
            raise NotFoundException("User not found")

        data = payload.model_dump(exclude_unset=True)  # only provided fields

        # Hash password if present
        if "password" in data:
            data["password"] = HashingUtility.hash_password(data["password"])

        return self.repo.update(db, user, data)

    def delete_user(self, db: Session, user_id: int) -> None:
        user = self.repo.get(db, user_id)
        if not user:
            raise NotFoundException("User not found")
        self.repo.delete(db, user)

    def get_user_by_username(self, db: Session, email: str):
        return self.repo.get_by_username(db, email)