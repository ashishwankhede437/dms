# File: `app/modules/users/auth_router.py`
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Body
from sqlalchemy.orm import Session

from core.security import AuthConfig
from db.base import get_db
from .schemas import UserCreate, UserRead, UserUpdate
from .repository import UserRepository
from .service import UserService
from core.logging import logger


router = APIRouter(prefix="/users", tags=["users"])

_repo = UserRepository()
_service = UserService(_repo)

@router.post("/", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreate,
                db: Session = Depends(get_db),
                current_user = Depends(AuthConfig.require_roles(["ADMIN"]))):
    logger.info("Creating new users")

    try:
        user = _service.create_user(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return user

@router.get("/{user_id}", response_model=UserRead)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = _service.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

@router.get("/", response_model=List[UserRead])
def list_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info("Listing of all users")
    return _service.list_users(db, skip=skip, limit=limit)

@router.patch("/{user_id}", response_model=UserRead)
def update_user(user_id: int, payload: UserUpdate = Body(...),
                db: Session = Depends(get_db),
                current_user = Depends(AuthConfig.require_roles(["ADMIN"]))):
    try:
        return _service.update_user(db, user_id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int,
                db: Session = Depends(get_db),
                current_user = Depends(AuthConfig.require_roles(["SUPER_ADMIN"]))):
    try:
        _service.delete_user(db, user_id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    return None