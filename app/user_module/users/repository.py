# File: `app/modules/users/repository.py`
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from . import models

class UserRepository:
    def get(self, db: Session, user_id: int) -> Optional[models.User]:
        return db.query(models.User).filter(models.User.id == user_id).first()

    def get_by_email(self, db: Session, email: str) -> Optional[models.User]:
        return db.query(models.User).filter(models.User.email == email).first()

    def get_by_username(self, db: Session, username: str) -> Optional[models.User]:
        return db.query(models.User).filter(models.User.username == username).first()

    def list(self, db: Session, skip: int = 0, limit: int = 100) -> List[models.User]:
        return db.query(models.User).offset(skip).limit(limit).all()

    def create(self, db: Session, user: models.User) -> models.User:
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def update(self, db: Session, user: models.User, changes: Dict[str, Any]) -> models.User:
        for k, v in changes.items():
            setattr(user, k, v)
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def delete(self, db: Session, user: models.User) -> None:
        db.delete(user)
        db.commit()