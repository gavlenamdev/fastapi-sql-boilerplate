"""User application service."""

from app.core.exceptions import ConflictException, ForbiddenException, NotFoundException
from app.core.security import hash_password
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.user import UserUpdate


class UserService:
    def __init__(self, user_repository: UserRepository) -> None:
        self._users = user_repository

    async def get(self, user_id: int) -> User:
        user = await self._users.get_by_id(user_id)
        if user is None:
            raise NotFoundException("User not found")
        return user

    async def list_users(self, page: int, page_size: int) -> tuple[list[User], int]:
        return await self._users.list_paginated(page=page, page_size=page_size)

    async def update(self, actor: User, user_id: int, payload: UserUpdate) -> User:
        self._assert_can_mutate(actor, user_id)
        user = await self.get(user_id)

        updates = payload.model_dump(exclude_unset=True)
        if "email" in updates and updates["email"] != user.email:
            existing = await self._users.get_by_email(updates["email"])
            if existing is not None and existing.id != user.id:
                raise ConflictException("Email already registered")
            user.email = updates["email"]
        if "password" in updates and updates["password"]:
            user.hashed_password = hash_password(updates["password"])
        if "full_name" in updates:
            user.full_name = updates["full_name"]
        if "is_active" in updates:
            if not actor.is_superuser:
                raise ForbiddenException("Only superusers can change active status")
            user.is_active = updates["is_active"]

        return await self._users.save(user)

    async def delete(self, actor: User, user_id: int) -> None:
        self._assert_can_mutate(actor, user_id)
        user = await self.get(user_id)
        await self._users.delete(user)

    @staticmethod
    def _assert_can_mutate(actor: User, user_id: int) -> None:
        if actor.id != user_id and not actor.is_superuser:
            raise ForbiddenException("You cannot modify this user")
