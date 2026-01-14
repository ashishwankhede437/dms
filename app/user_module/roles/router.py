# python
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from db.base import get_db
from util.app_exceptions import BadRequestException, NotFoundException
from .schemas import RoleCreate, RoleRead
from .repository import RoleRepository
from .service import RoleService

router = APIRouter(prefix="/roles", tags=["roles"])

_repo = RoleRepository()
_service = RoleService(_repo)

@router.post("/", response_model=RoleRead, status_code=status.HTTP_201_CREATED)
def create_role(payload: RoleCreate, db: Session = Depends(get_db)):
    try:
        role = _service.create_role(db, payload)
    except ValueError as exc:
        raise BadRequestException(str(exc))
    return role

@router.get("/{role_id}", response_model=RoleRead)
def get_role(role_id: int, db: Session = Depends(get_db)):
    role = _service.get_role(db, role_id)
    if not role:
        raise NotFoundException("Role not found")
    return role

@router.get("/", response_model=List[RoleRead])
def list_roles(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return _service.list_roles(db, skip=skip, limit=limit)