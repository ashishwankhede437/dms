from fastapi import Request
from fastapi.responses import JSONResponse

from db.events import current_user_id
from util.jwt_util import JWTUtil

# PUBLIC_PATHS = (
#     "/auth",
#     "/docs",
#     "/redoc",
#     "/openapi.json",
#     "/health",
# )

class AuthMiddleware:

    # created by / updated by
    # user id in logs
    @staticmethod
    async def audit_middleware(request: Request, call_next):
        token_ctx = None

        try:
            token = JWTUtil.extract_token(request)
            user = JWTUtil.verify_access_token(token)

            token_ctx = current_user_id.set(user["user_id"])
            request.state.user = user

        except Exception:
            token_ctx = current_user_id.set(None)

        try:
            response = await call_next(request)
            return response
        finally:
            if token_ctx is not None:
                current_user_id.reset(token_ctx)
