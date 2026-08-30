"""Authentication endpoints."""

from typing import Annotated

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, status

from app.containers import Container
from app.schemas.auth import LoginRequest, RefreshRequest, RegisterRequest, TokenPair
from app.schemas.common import ApiResponse
from app.schemas.user import UserPublic
from app.services.auth import AuthService

router = APIRouter()


@router.post(
    "/register",
    response_model=ApiResponse[UserPublic],
    status_code=status.HTTP_201_CREATED,
)
@inject
async def register(
    payload: RegisterRequest,
    auth_service: Annotated[AuthService, Depends(Provide[Container.auth_service])],
) -> ApiResponse[UserPublic]:
    user = await auth_service.register(payload)
    return ApiResponse(status=True, message="User created", data=UserPublic.model_validate(user))


@router.post("/login", response_model=ApiResponse[TokenPair])
@inject
async def login(
    payload: LoginRequest,
    auth_service: Annotated[AuthService, Depends(Provide[Container.auth_service])],
) -> ApiResponse[TokenPair]:
    tokens = await auth_service.login(payload)
    return ApiResponse(status=True, message="Login successful", data=tokens)


@router.post("/refresh", response_model=ApiResponse[TokenPair])
@inject
async def refresh(
    payload: RefreshRequest,
    auth_service: Annotated[AuthService, Depends(Provide[Container.auth_service])],
) -> ApiResponse[TokenPair]:
    tokens = await auth_service.refresh(payload.refresh_token)
    return ApiResponse(status=True, message="Token refreshed", data=tokens)
