
from fastapi import FastAPI

from app.user_module.roles.router import router as roles_router
from app.user_module.users.router import router as users_router
from app.identity_module.auth_router import router as auth_router


from app.user_module.users.models import User as user_models
from app.user_module.roles.models import Role as role_models
from app.user_module.user_role.models import UserRole as user_role_models
from core.exceptions import register_exception_handlers
from middleware.audit import AuthMiddleware
from db.base import engine
from middleware.correlation import LogsMiddleware
from util.app_exceptions import AppException

app = FastAPI()

app.include_router(roles_router)
app.include_router(users_router)
app.include_router(auth_router)

app.middleware("http")(AuthMiddleware.audit_middleware)
app.middleware("http")(LogsMiddleware.correlation_middleware)
register_exception_handlers(app)


role_models.metadata.create_all(bind=engine)
user_models.metadata.create_all(bind=engine)
user_role_models.metadata.create_all(bind=engine)

