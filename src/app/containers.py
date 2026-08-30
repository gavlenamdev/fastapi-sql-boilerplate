"""Dependency-injector application container."""

from dependency_injector import containers, providers

from app.core.config import get_settings
from app.db.session import Database
from app.repositories.user import UserRepository
from app.services.auth import AuthService
from app.services.user import UserService


class Container(containers.DeclarativeContainer):
    wiring_config = containers.WiringConfiguration(
        modules=[
            "app.api.deps",
            "app.api.v1.endpoints.auth",
            "app.api.v1.endpoints.users",
            "app.api.v1.endpoints.health",
        ]
    )

    config = providers.Configuration()
    settings = providers.Singleton(get_settings)

    db = providers.Singleton(
        Database,
        url=config.database_url,
        echo=config.debug,
    )

    user_repository = providers.Factory(
        UserRepository,
        session_factory=db.provided.session_factory,
    )

    auth_service = providers.Factory(
        AuthService,
        user_repository=user_repository,
        settings=settings,
    )

    user_service = providers.Factory(
        UserService,
        user_repository=user_repository,
    )
