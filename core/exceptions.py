from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError, HTTPException
from fastapi import status
import logging

from util.app_exceptions import AppException

logger = logging.getLogger("app_logger")

def register_exception_handlers(app: FastAPI):

    # Handle HTTPException (JWT errors and others)
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        logger.warning(
            f"HTTPException: {exc.detail} | Path: {request.url.path}"
        )
        return JSONResponse(
            status_code=exc.status_code,
            content={"message": exc.detail, "path": str(request.url.path)},
        )

    # Handle validation errors from Pydantic
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        logger.warning(
            f"Validation error: {exc.errors()} | Path: {request.url.path}"
        )
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"message": "Validation failed", "errors": exc.errors()},
        )

    # Handle custom application exceptions
    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        logger.error(
            f"AppException: {exc} | Path: {request.url.path}", exc_info=True)
        return JSONResponse(
            status_code=exc.status_code,
            content={"message": exc.message, "path": str(request.url.path)},
        )

    # Catch all unhandled exceptions
    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        logger.error(
            f"Unhandled exception: {exc} | Path: {request.url.path}", exc_info=True
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"message": "Internal server error", "path": str(request.url.path)},
        )

