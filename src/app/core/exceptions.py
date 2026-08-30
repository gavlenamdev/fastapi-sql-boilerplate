"""Application exception hierarchy used by centralized handlers."""

from typing import Any


class AppException(Exception):
    def __init__(
        self,
        message: str,
        status_code: int = 400,
        data: dict[str, Any] | None = None,
    ) -> None:
        self.message = message
        self.status_code = status_code
        self.data = data or {}
        super().__init__(message)


class BadRequestException(AppException):
    def __init__(self, message: str = "Bad request", data: dict[str, Any] | None = None) -> None:
        super().__init__(message=message, status_code=400, data=data)


class UnauthorizedException(AppException):
    def __init__(
        self,
        message: str = "Not authenticated",
        data: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message=message, status_code=401, data=data)


class ForbiddenException(AppException):
    def __init__(self, message: str = "Forbidden", data: dict[str, Any] | None = None) -> None:
        super().__init__(message=message, status_code=403, data=data)


class NotFoundException(AppException):
    def __init__(
        self,
        message: str = "Resource not found",
        data: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message=message, status_code=404, data=data)


class ConflictException(AppException):
    def __init__(self, message: str = "Conflict", data: dict[str, Any] | None = None) -> None:
        super().__init__(message=message, status_code=409, data=data)


class ServiceUnavailableException(AppException):
    def __init__(
        self,
        message: str = "Service unavailable",
        data: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message=message, status_code=503, data=data)
