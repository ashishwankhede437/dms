from datetime import timedelta

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from core.logging import logger
from util.app_exceptions import UnauthorizedException
from util.hashing_util import HashingUtility

from db.base import get_db
from app.user_module.users.service import UserService
from app.user_module.users.repository import UserRepository
from decouple import config

from util.jwt_util import JWTUtil

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


_repo = UserRepository()
_service = UserService(_repo)


@router.post("/login")
def login(request: OAuth2PasswordRequestForm = Depends(OAuth2PasswordRequestForm), db: Session = Depends(get_db)):
    user = _service.get_user_by_username(db,request.username)
    logger.info("Login attempt for user: %s", request.username)
    if not user:
        logger.warning("Login failed: User not found")
        raise UnauthorizedException("Invalid credentials")
    if not HashingUtility.verify_password(request.password, user.password):
        logger.warning("Login failed: Incorrect password for user %s", request.username)
        raise UnauthorizedException("Invalid credentials")
    # generate jwt token
    access_token_expires = timedelta(
        minutes=config("ACCESS_TOKEN_EXPIRE_MINUTES", cast=int, default=30)
    )
    roles = [role.name for role in user.roles]
    data = {
        "sub": user.username,
        "roles": roles,
        "user_id": user.id
    }
    access_token = JWTUtil.create_access_token(
        data, expires_delta=access_token_expires
    )
    logger.info("Login successful for user: %s", request.username)
    return {"access_token":access_token, "token_type":"bearer"}