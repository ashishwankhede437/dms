# python
from typing import List
from sqlalchemy.orm import Session

from util.app_exceptions import BadRequestException
from .repository import RoleRepository
from .schemas import RoleCreate
from . import models

class RoleService:
    def __init__(self, repo: RoleRepository):
        self.repo = repo

    def create_role(self, db: Session, payload: RoleCreate) -> models.Role:
        existing = self.repo.get_by_name(db, payload.name)
        if existing:
            raise BadRequestException(f"Role with name '{payload.name}' already exists")
        return self.repo.create(db, payload.model_dump())

    def get_role(self, db: Session, role_id: int) -> models.Role | None:
        return self.repo.get(db, role_id)

    def list_roles(self, db: Session, skip: int = 0, limit: int = 100) -> List[models.Role]:
        return self.repo.list(db, skip=skip, limit=limit)