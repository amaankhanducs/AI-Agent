"""SQLModel implementation of the user repository port."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from ai_agent.domain.entities import UserEntity, UserSettingsEntity
from ai_agent.domain.ports.repositories import IUserRepository
from ai_agent.infrastructure.models import User, UserSettings


class SQLUserRepository(IUserRepository):
    """PostgreSQL-backed user repository using SQLModel.

    Args:
        session: Active async database session.
    """

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, user: UserEntity) -> UserEntity:
        """Create a new user record.

        Args:
            user: User entity with data to persist.

        Returns:
            The created user entity with generated ID and timestamps.
        """
        db_user = User(
            email=user.email,
            hashed_password=user.hashed_password,
            full_name=user.full_name,
            is_active=user.is_active,
            is_superuser=user.is_superuser,
        )
        self._session.add(db_user)
        await self._session.flush()
        await self._session.refresh(db_user)
        return self._to_entity(db_user)

    async def get_by_id(self, user_id: int) -> UserEntity | None:
        """Retrieve a user by primary key.

        Args:
            user_id: The user's database ID.

        Returns:
            User entity if found, None otherwise.
        """
        result = await self._session.get(User, user_id)
        return self._to_entity(result) if result else None

    async def get_by_email(self, email: str) -> UserEntity | None:
        """Retrieve a user by email address.

        Args:
            email: The email to search for.

        Returns:
            User entity if found, None otherwise.
        """
        stmt = select(User).where(User.email == email)
        result = await self._session.execute(stmt)
        db_user = result.scalar_one_or_none()
        return self._to_entity(db_user) if db_user else None

    async def update(self, user: UserEntity) -> UserEntity:
        """Update an existing user record.

        Args:
            user: User entity with updated fields.

        Returns:
            The updated user entity.
        """
        db_user = await self._session.get(User, user.id)
        if db_user:
            db_user.email = user.email
            db_user.full_name = user.full_name
            db_user.is_active = user.is_active
            db_user.is_superuser = user.is_superuser
            db_user.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
            self._session.add(db_user)
            await self._session.flush()
            await self._session.refresh(db_user)
            return self._to_entity(db_user)
        return user

    async def get_settings(self, user_id: int) -> UserSettingsEntity | None:
        """Retrieve user settings.

        Args:
            user_id: The user's database ID.

        Returns:
            Settings entity if found, None otherwise.
        """
        stmt = select(UserSettings).where(UserSettings.user_id == user_id)
        result = await self._session.execute(stmt)
        db_settings = result.scalar_one_or_none()
        if db_settings:
            return UserSettingsEntity(
                id=db_settings.id,
                user_id=db_settings.user_id,
                theme=db_settings.theme,
                language=db_settings.language,
                created_at=db_settings.created_at,
                updated_at=db_settings.updated_at,
            )
        return None

    async def create_settings(self, settings: UserSettingsEntity) -> UserSettingsEntity:
        """Create user settings.

        Args:
            settings: Settings entity with data to persist.

        Returns:
            The created settings entity.
        """
        db_settings = UserSettings(
            user_id=settings.user_id,
            theme=settings.theme,
            language=settings.language,
        )
        self._session.add(db_settings)
        await self._session.flush()
        await self._session.refresh(db_settings)
        return UserSettingsEntity(
            id=db_settings.id,
            user_id=db_settings.user_id,
            theme=db_settings.theme,
            language=db_settings.language,
            created_at=db_settings.created_at,
            updated_at=db_settings.updated_at,
        )

    @staticmethod
    def _to_entity(db_user: User) -> UserEntity:
        """Convert ORM model to domain entity.

        Args:
            db_user: SQLModel User instance.

        Returns:
            Domain UserEntity.
        """
        return UserEntity(
            id=db_user.id,
            email=db_user.email,
            hashed_password=db_user.hashed_password,
            full_name=db_user.full_name,
            is_active=db_user.is_active,
            is_superuser=db_user.is_superuser,
            created_at=db_user.created_at,
            updated_at=db_user.updated_at,
        )
