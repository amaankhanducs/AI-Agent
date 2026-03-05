"""User service — handles registration, login, and user retrieval."""

from __future__ import annotations

from ai_agent.domain.entities import UserEntity
from ai_agent.domain.exceptions import AuthenticationError, ConflictError, NotFoundError
from ai_agent.domain.ports.repositories import IUserRepository
from ai_agent.domain.ports.security import IPasswordHasher, ITokenService
from ai_agent.infrastructure.logging import get_logger

logger = get_logger(__name__)


class UserService:
    """Application service for user management.

    Orchestrates user registration, authentication, and retrieval
    using injected port implementations. Never accesses infrastructure directly.

    Args:
        user_repo: User data persistence port.
        password_hasher: Password hashing port.
        token_service: JWT token management port.
    """

    def __init__(
        self,
        user_repo: IUserRepository,
        password_hasher: IPasswordHasher,
        token_service: ITokenService,
    ) -> None:
        self._user_repo = user_repo
        self._password_hasher = password_hasher
        self._token_service = token_service

    async def register(
        self,
        email: str,
        password: str,
        full_name: str,
    ) -> UserEntity:
        """Register a new user account.

        Creates the user with a bcrypt-hashed password. Rejects
        duplicate email addresses with a ConflictError.

        Args:
            email: User's email address.
            password: Plaintext password to hash.
            full_name: User's display name.

        Returns:
            The created UserEntity (with hashed password).

        Raises:
            ConflictError: If a user with this email already exists.
        """
        existing = await self._user_repo.get_by_email(email)
        if existing:
            raise ConflictError(
                message=f"User with email '{email}' already exists",
                code="USER_EXISTS",
            )

        hashed = self._password_hasher.hash(password)
        user = UserEntity(
            email=email,
            hashed_password=hashed,
            full_name=full_name,
        )
        created_user = await self._user_repo.create(user)
        logger.info("user_registered", user_id=created_user.id, email=email)
        return created_user

    async def login(
        self,
        email: str,
        password: str,
    ) -> tuple[str, UserEntity]:
        """Authenticate a user and return a JWT token.

        Validates credentials against stored bcrypt hash and generates
        a JWT token containing the user's ID and email.

        Args:
            email: User's email address.
            password: Plaintext password to verify.

        Returns:
            Tuple of (JWT token string, authenticated UserEntity).

        Raises:
            AuthenticationError: If credentials are invalid.
        """
        user = await self._user_repo.get_by_email(email)
        if not user:
            raise AuthenticationError(
                message="Invalid email or password",
                code="INVALID_CREDENTIALS",
            )

        if not self._password_hasher.verify(password, user.hashed_password):
            raise AuthenticationError(
                message="Invalid email or password",
                code="INVALID_CREDENTIALS",
            )

        if not user.is_active:
            raise AuthenticationError(
                message="User account is deactivated",
                code="ACCOUNT_DEACTIVATED",
            )

        token = self._token_service.create_token(
            data={"sub": str(user.id), "email": user.email}
        )
        logger.info("user_login", user_id=user.id, email=email)
        return token, user

    async def get_user_by_email(self, email: str) -> UserEntity:
        """Retrieve a user by their email address.

        Args:
            email: Email to search for.

        Returns:
            The found UserEntity.

        Raises:
            NotFoundError: If no user with this email exists.
        """
        user = await self._user_repo.get_by_email(email)
        if not user:
            raise NotFoundError(
                message=f"User with email '{email}' not found",
                code="USER_NOT_FOUND",
            )
        return user

    async def get_user_by_id(self, user_id: int) -> UserEntity:
        """Retrieve a user by their ID.

        Args:
            user_id: User's database ID.

        Returns:
            The found UserEntity.

        Raises:
            NotFoundError: If no user with this ID exists.
        """
        user = await self._user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundError(
                message=f"User with ID {user_id} not found",
                code="USER_NOT_FOUND",
            )
        return user
