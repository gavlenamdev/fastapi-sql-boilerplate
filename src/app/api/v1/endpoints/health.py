"""Liveness and readiness probes."""

from typing import Annotated

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends

from app.containers import Container
from app.core.exceptions import ServiceUnavailableException
from app.db.session import Database
from app.schemas.common import ApiResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=ApiResponse[dict])
async def health() -> ApiResponse[dict]:
    return ApiResponse(status=True, message="OK", data={"status": "ok"})


@router.get("/ready", response_model=ApiResponse[dict])
@inject
async def ready(
    db: Annotated[Database, Depends(Provide[Container.db])],
) -> ApiResponse[dict]:
    try:
        await db.ping()
    except Exception as exc:
        raise ServiceUnavailableException("Database is not ready") from exc
    return ApiResponse(status=True, message="Ready", data={"database": "ok"})
