from datetime import datetime, timezone

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import DataError, IntegrityError

from app.core.exceptions import SDMSException
from app.core.logging import logger


def error_body(status_code: int, error_code: str, message: str,
               path: str, details=None) -> dict:
    """The ONE error format used by the whole API."""
    return {
        "status": status_code,
        "error": error_code,
        "message": message,
        "details": details or {},
        "path": path,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    details = [
        {"field": ".".join(str(p) for p in err["loc"]), "message": err["msg"]}
        for err in exc.errors()
    ]
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content=error_body(422, "VALIDATION_ERROR", "Invalid request data",
                           request.url.path, {"errors": details}),
    )


async def data_error_handler(request: Request, exc: Exception):
    return JSONResponse(status_code=422, content=error_body(
        422, "VALIDATION_ERROR", "A value is out of range", request.url.path))


async def integrity_error_handler(request: Request, exc: IntegrityError):
    logger.warning("Integrity error on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=409, content=error_body(
        409, "CONFLICT", "This value conflicts with existing data", request.url.path))


async def unhandled_exception_handler(request: Request, exc: Exception):
    # Log the full stack trace, but never send it to the client.
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content=error_body(500, "INTERNAL_ERROR", "An unexpected error occurred",
                           request.url.path),
    )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(SDMSException, sdms_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(DataError, data_error_handler)
    app.add_exception_handler(OverflowError, data_error_handler)
    app.add_exception_handler(IntegrityError, integrity_error_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)


async def sdms_exception_handler(request: Request, exc: SDMSException):
    headers = {"WWW-Authenticate": "Bearer"} if exc.status_code == 401 else None
    return JSONResponse(
        status_code=exc.status_code,
        content=error_body(exc.status_code, exc.error_code, exc.message,
                           request.url.path, exc.details),
        headers=headers,
    )