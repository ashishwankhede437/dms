# python
from typing import List
from sqlalchemy.orm import Session

from util.app_exceptions import BadRequestException
from .repository import RoleRepository
from .schemas import RoleCreate
from . import models
from core.logging import logger


class RoleService:
    def __init__(self, repo: RoleRepository):
        self.repo = repo

    def create_role(self, db: Session, payload: RoleCreate) -> models.Role:
        logger.debug("Checking if role already exists", extra={"role_name": payload.name}, )
        existing = self.repo.get_by_name(db, payload.name)
        if existing:
            raise BadRequestException(f"Role with name '{payload.name}' already exists")
        logger.info("Creating new role", extra={"role_name": payload.name}, )
        role = self.repo.create(db, payload.model_dump())
        logger.info("Role created in database", extra={"role_id": role.id, "role_name": role.name}, )
        return role

    def get_role(self, db: Session, role_id: int) -> models.Role | None:
        logger.debug("Fetching role by id", extra={"role_id": role_id}, )
        return self.repo.get(db, role_id)

    def list_roles(self, db: Session, skip: int = 0, limit: int = 100) -> List[models.Role]:
        logger.debug("Listing roles", extra={"skip": skip, "limit": limit}, )
        return self.repo.list(db, skip=skip, limit=limit)
