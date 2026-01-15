# File: app/modules/users/service.py
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from core.logging import logger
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
        logger.info("user.create.started", extra={"email": payload.email})
        try:
            if self.repo.get_by_email(db, payload.email):
                raise BadRequestException(f"User with email {payload.email} already exists")

            data = payload.model_dump(exclude={"roles"})

            if data.get("password"):
                data["password"] = HashingUtility.hash_password(data["password"])

            user = models.User(**data)

            if payload.roles:
                roles = db.query(Role).filter(Role.id.in_(payload.roles)).all()
                if len(roles) != len(payload.roles):
                    raise BadRequestException("One or more roles are invalid")
                user.roles = roles

            logger.info("user.create.success", extra={"user_id": user.id}, )
            return self.repo.create(db, user)

        except BadRequestException:
            raise  # rethrow domain errors untouched

        except SQLAlchemyError as exc:
            logger.exception("database error while creating user")
            raise BadRequestException("Failed to create user")

    def get_user(self, db: Session, user_id: int) -> models.User:
        logger.debug("user.get", extra={"user_id": user_id})
        user = self.repo.get(db, user_id)
        if not user:
            raise NotFoundException("User not found")
        return user

    def list_users(
            self, db: Session, skip: int = 0, limit: int = 100
    ) -> List[models.User]:
        logger.debug("user.list", extra={"skip": skip, "limit": limit}, )
        return self.repo.list(db, skip=skip, limit=limit)

    def update_user(
            self, db: Session, user_id: int, payload: UserUpdate
    ) -> models.User:
        logger.info("user.update.started", extra={"user_id": user_id})
        user = self.repo.get(db, user_id)
        if not user:
            raise NotFoundException("User not found")

        try:
            data = payload.model_dump(exclude_unset=True)

            if "password" in data:
                data["password"] = HashingUtility.hash_password(data["password"])

            logger.info("user.update.success", extra={"user_id": user_id}, )
            return self.repo.update(db, user, data)

        except SQLAlchemyError:
            logger.exception("database error while updating user")
            raise BadRequestException("Failed to update user")

    def delete_user(self, db: Session, user_id: int) -> None:
        logger.info("user.delete.started", extra={"user_id": user_id})
        user = self.repo.get(db, user_id)
        if not user:
            raise NotFoundException("User not found")

        try:
            logger.info("user.delete.success", extra={"user_id": user_id}, )
            self.repo.delete(db, user)
        except SQLAlchemyError:
            logger.exception("database error while deleting user")
            raise BadRequestException("Failed to delete user")

    def get_user_by_username(self, db: Session, username: str) -> models.User:
        logger.info("user.get_by_username.started", extra={"username": username})
        user = self.repo.get_by_username(db, username)
        if not user:
            raise NotFoundException("User not found")
        return user
