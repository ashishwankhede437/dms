# python
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from db.base import get_db
from util.app_exceptions import BadRequestException, NotFoundException
from .schemas import RoleCreate, RoleRead
from .repository import RoleRepository
from .service import RoleService
from core.logging import logger

router = APIRouter(prefix="/roles", tags=["roles"])

_repo = RoleRepository()
_service = RoleService(_repo)


@router.post("/", response_model=RoleRead, status_code=status.HTTP_201_CREATED)
def create_role(payload: RoleCreate, db: Session = Depends(get_db)):
    logger.info("Create role request received", extra={"role_name": payload.name})
    try:
        role = _service.create_role(db, payload)
        return role
    except ValueError as exc:
        raise BadRequestException(str(exc))
    except Exception:
        logger.exception("Unexpected error while creating role")
        raise


@router.get("/{role_id}", response_model=RoleRead)
def get_role(role_id: int, db: Session = Depends(get_db)):
    logger.info("Get role request received", extra={"role_id": role_id})
    role = _service.get_role(db, role_id)
    if not role:
        logger.warning("Role not found", extra={"role_id": role_id})
        raise NotFoundException("Role not found")
    return role


@router.get("/", response_model=List[RoleRead])
def list_roles(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info("List roles request received", extra={"skip": skip, "limit": limit}, )
    return _service.list_roles(db, skip=skip, limit=limit)
