from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any, List
from fastapi import Request, HTTPException, status

import jwt
from jwt import PyJWTError
from decouple import config


SECRET_KEY: str = config("SECRET_KEY")
ALGORITHM: str = config("ALGORITHM", default="HS256")
ACCESS_TOKEN_EXPIRE_MINUTES: int = config(
    "ACCESS_TOKEN_EXPIRE_MINUTES",
    cast=int,
    default=30,
)

ISSUER: str = config("JWT_ISSUER", default="my-app")
AUDIENCE: str = config("JWT_AUDIENCE", default="my-app-users")

class JWTUtil:

    def create_access_token(
        data: Dict[str, Any],
        expires_delta: Optional[timedelta] = None,
    ) -> str:
        to_encode = data.copy()

        expire = datetime.now(timezone.utc) + (
            expires_delta
            if expires_delta
            else timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        )

        to_encode.update(
            {
                "exp": expire,
                "iat": datetime.now(timezone.utc),
                "iss": ISSUER,
                "aud": AUDIENCE,
                "type": "access",
            }
        )

        return jwt.encode(
            to_encode,
            SECRET_KEY,
            algorithm=ALGORITHM,
        )

    def verify_access_token(token: str) -> Dict[str, Any]:
        try:
            payload = jwt.decode(
                token,
                SECRET_KEY,
                algorithms=[ALGORITHM],
                audience=AUDIENCE,
                issuer=ISSUER,
            )



            if payload.get("type") != "access":
                raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type",
                headers={"WWW-Authenticate": "Bearer"},
            )


            user_id: Optional[int] = payload.get("user_id")
            username: Optional[str] = payload.get("sub")
            roles: List[str] = payload.get("roles", [])

            if not user_id:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User ID missing in token",
                )

            if not username:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Username missing in token",
                )

            return {
                "user_id": user_id,
                "username": username,
                "roles": roles,
            }


        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired",
            )

        except jwt.InvalidTokenError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token",
            )

    def extract_token(request: Request) -> str:
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authorization header missing",
            )

        scheme, _, token = auth_header.partition(" ")

        if scheme.lower() != "bearer" or not token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authorization header",
            )

        return token

    def verify_reset_token(token: str) -> str:
        try:
            payload = jwt.decode(
                token,
                SECRET_KEY,
                algorithms=[ALGORITHM],
                audience=AUDIENCE,
                issuer=ISSUER,
            )

            if payload.get("type") != "password_reset":
                raise ValueError("Invalid token type")

            email: Optional[str] = payload.get("sub")
            if not email:
                raise ValueError("Token missing email")

            return email

        except PyJWTError as exc:
            raise ValueError("Invalid or expired reset token") from exc
