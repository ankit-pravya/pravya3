"""Custom exception classes and FastAPI exception handlers."""

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse


class PravyaException(Exception):
    """Base exception for Pravya application."""
    def __init__(self, message: str, code: str = "INTERNAL_ERROR", status_code: int = 500):
        self.message = message
        self.code = code
        self.status_code = status_code
        super().__init__(message)


class NotFoundException(PravyaException):
    def __init__(self, resource: str = "Resource"):
        super().__init__(f"{resource} not found", "NOT_FOUND", 404)


class DuplicateException(PravyaException):
    def __init__(self, field: str, value: str = ""):
        super().__init__(f"{field} already exists", f"DUPLICATE_{field.upper()}", 409)


class UnauthorizedException(PravyaException):
    def __init__(self, message: str = "Unauthorized"):
        super().__init__(message, "UNAUTHORIZED", 401)


class ForbiddenException(PravyaException):
    def __init__(self, message: str = "Forbidden"):
        super().__init__(message, "FORBIDDEN", 403)


class ValidationException(PravyaException):
    def __init__(self, message: str, field: str | None = None):
        self.field = field
        super().__init__(message, "VALIDATION_ERROR", 422)


class RateLimitException(PravyaException):
    def __init__(self):
        super().__init__("Rate limit exceeded", "RATE_LIMIT", 429)


class FileTooLargeException(PravyaException):
    def __init__(self, max_size_mb: int = 5):
        super().__init__(f"File exceeds maximum size of {max_size_mb}MB", "FILE_TOO_LARGE", 413)


def register_exception_handlers(app: FastAPI) -> None:
    """Register custom exception handlers on the FastAPI app."""

    @app.exception_handler(PravyaException)
    async def pravya_exception_handler(request: Request, exc: PravyaException):
        errors = [{"message": exc.message, "code": exc.code}]
        if isinstance(exc, ValidationException) and exc.field:
            errors[0]["field"] = exc.field
        return JSONResponse(
            status_code=exc.status_code,
            content={"success": False, "data": None, "errors": errors},
        )

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "data": None,
                "errors": [{"message": exc.detail, "code": "HTTP_ERROR"}],
            },
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "data": None,
                "errors": [{"message": "Internal server error", "code": "INTERNAL_ERROR"}],
            },
        )
