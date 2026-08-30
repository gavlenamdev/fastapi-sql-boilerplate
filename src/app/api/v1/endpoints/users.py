"""User resource endpoints."""

from typing import Annotated

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, Query, status

from app.api.deps import CurrentUser
from app.containers import Container
from app.schemas.common import ApiResponse, Page
from app.schemas.user import UserPublic, UserUpdate
from app.services.user import UserService

router = APIRouter()


@router.get("/me", response_model=ApiResponse[UserPublic])
async def read_me(current_user: CurrentUser) -> ApiResponse[UserPublic]:
    return ApiResponse(
        status=True,
        message="Current user retrieved",
        data=UserPublic.model_validate(current_user),
    )


@router.get("", response_model=ApiResponse[Page[UserPublic]])
@inject
async def list_users(
    current_user: CurrentUser,
    user_service: Annotated[UserService, Depends(Provide[Container.user_service])],
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> ApiResponse[Page[UserPublic]]:
    _ = current_user
    items, total = await user_service.list_users(page=page, page_size=page_size)
    return ApiResponse(
        status=True,
        message="Users retrieved",
        data=Page(
            items=[UserPublic.model_validate(item) for item in items],
            total=total,
            page=page,
            page_size=page_size,
        ),
    )


@router.get("/{user_id}", response_model=ApiResponse[UserPublic])
@inject
async def get_user(
    user_id: int,
    current_user: CurrentUser,
    user_service: Annotated[UserService, Depends(Provide[Container.user_service])],
) -> ApiResponse[UserPublic]:
    _ = current_user
    user = await user_service.get(user_id)
    return ApiResponse(status=True, message="User retrieved", data=UserPublic.model_validate(user))


@router.patch("/{user_id}", response_model=ApiResponse[UserPublic])
@inject
async def update_user(
    user_id: int,
    payload: UserUpdate,
    current_user: CurrentUser,
    user_service: Annotated[UserService, Depends(Provide[Container.user_service])],
) -> ApiResponse[UserPublic]:
    user = await user_service.update(current_user, user_id, payload)
    return ApiResponse(status=True, message="User updated", data=UserPublic.model_validate(user))


@router.delete("/{user_id}", response_model=ApiResponse[dict], status_code=status.HTTP_200_OK)
@inject
async def delete_user(
    user_id: int,
    current_user: CurrentUser,
    user_service: Annotated[UserService, Depends(Provide[Container.user_service])],
) -> ApiResponse[dict]:
    await user_service.delete(current_user, user_id)
    return ApiResponse(status=True, message="User deleted", data={})
