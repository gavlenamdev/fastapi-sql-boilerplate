"""Shared FastAPI dependencies."""

from typing import Annotated

from dependency_injector.wiring import Provide, inject
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.containers import Container
from app.core.exceptions import UnauthorizedException
from app.models.user import User
from app.services.auth import AuthService

bearer_scheme = HTTPBearer(auto_error=False)


@inject
async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    auth_service: Annotated[AuthService, Depends(Provide[Container.auth_service])],
) -> User:
    if credentials is None:
        raise UnauthorizedException("Not authenticated")
    return await auth_service.get_current_user(credentials.credentials)


CurrentUser = Annotated[User, Depends(get_current_user)]
