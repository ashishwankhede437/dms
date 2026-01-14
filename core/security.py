from typing import Annotated

from fastapi import HTTPException, status
from fastapi.params import Depends
from fastapi.security import OAuth2PasswordBearer

from util.jwt_util import JWTUtil

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


class AuthConfig:

    def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]):
        return JWTUtil.verify_access_token(token)

    def require_roles(required_roles: list[str]):
        def role_checker(user=Depends(AuthConfig.get_current_user)):
            if not any(role in user["roles"] for role in required_roles):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Insufficient permissions"
                )
            return user
        return role_checker