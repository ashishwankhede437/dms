# python
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from . import models

class RoleRepository:
    def get(self, db: Session, role_id: int) -> Optional[models.Role]:
        return db.query(models.Role).filter(models.Role.id == role_id).first()

    def get_by_name(self, db: Session, name: str) -> Optional[models.Role]:
        return db.query(models.Role).filter(models.Role.name == name).first()

    def list(self, db: Session, skip: int = 0, limit: int = 100) -> List[models.Role]:
        return db.query(models.Role).offset(skip).limit(limit).all()

    def create(self, db: Session, role_in: Dict[str, Any]) -> models.Role:
        role = models.Role(**role_in)
        db.add(role)
        db.commit()
        db.refresh(role)
        return role