"""Authentication and token services."""

from app.core.config import Settings
from app.core.exceptions import ConflictException, UnauthorizedException
from app.core.security import create_token, decode_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest, TokenPair


class AuthService:
    def __init__(self, user_repository: UserRepository, settings: Settings) -> None:
        self._users = user_repository
        self._settings = settings

    async def register(self, payload: RegisterRequest) -> User:
        existing = await self._users.get_by_email(payload.email)
        if existing is not None:
            raise ConflictException("Email already registered")

        is_first_user = (await self._users.count()) == 0
        user = User(
            email=payload.email,
            hashed_password=hash_password(payload.password),
            full_name=payload.full_name,
            is_active=True,
            is_superuser=is_first_user,
        )
        return await self._users.add(user)

    async def login(self, payload: LoginRequest) -> TokenPair:
        user = await self._users.get_by_email(payload.email)
        if user is None or not verify_password(payload.password, user.hashed_password):
            raise UnauthorizedException("Invalid email or password")
        if not user.is_active:
            raise UnauthorizedException("User is inactive")
        return self._issue_tokens(user)

    async def refresh(self, refresh_token: str) -> TokenPair:
        payload = decode_token(refresh_token, self._settings, expected_type="refresh")
        user = await self._users.get_by_id(int(payload["sub"]))
        if user is None or not user.is_active:
            raise UnauthorizedException("Invalid refresh token")
        return self._issue_tokens(user)

    async def get_current_user(self, token: str) -> User:
        payload = decode_token(token, self._settings, expected_type="access")
        user = await self._users.get_by_id(int(payload["sub"]))
        if user is None:
            raise UnauthorizedException("User not found")
        if not user.is_active:
            raise UnauthorizedException("User is inactive")
        return user

    def _issue_tokens(self, user: User) -> TokenPair:
        subject = str(user.id)
        return TokenPair(
            access_token=create_token(subject, "access", self._settings),
            refresh_token=create_token(subject, "refresh", self._settings),
        )
