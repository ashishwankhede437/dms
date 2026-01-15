from typing import List
from fastapi import APIRouter, Depends, Body
from sqlalchemy.orm import Session

from core.security import AuthConfig
from db.base import get_db
from core.logging import logger
from .schemas import UserCreate, UserRead, UserUpdate
from .repository import UserRepository
from .service import UserService

# New router for user management
router = APIRouter(prefix="/users", tags=["users"])

_repo = UserRepository()
_service = UserService(_repo)


@router.post("/", response_model=UserRead, status_code=201)
def create_user(
    payload: UserCreate,
    db: Session = Depends(get_db),
    current_user=Depends(AuthConfig.require_roles(["ADMIN"])),
):
    logger.info("create_user called")
    return _service.create_user(db, payload)


@router.get("/{user_id}", response_model=UserRead)
def get_user(user_id: int, db: Session = Depends(get_db)):
    logger.debug("get_user called", extra={"user_id": user_id})
    user = _service.get_user(db, user_id)
    return user


@router.get("/", response_model=List[UserRead])
def list_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info("list_users called", extra={"skip": skip, "limit": limit})
    return _service.list_users(db, skip=skip, limit=limit)


@router.patch("/{user_id}", response_model=UserRead)
def update_user(
    user_id: int,
    payload: UserUpdate = Body(...),
    db: Session = Depends(get_db),
    current_user=Depends(AuthConfig.require_roles(["ADMIN"])),
):
    logger.info("update_user called", extra={"user_id": user_id})
    return _service.update_user(db, user_id, payload)


@router.delete("/{user_id}", status_code=204)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(AuthConfig.require_roles(["SUPER_ADMIN"])),
):
    logger.info("delete_user called", extra={"user_id": user_id})
    _service.delete_user(db, user_id)
    return None
