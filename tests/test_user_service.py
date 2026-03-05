"""Unit tests for UserService."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

import pytest

from ai_agent.application.user_service import UserService
from ai_agent.domain.entities import UserEntity
from ai_agent.domain.exceptions import AuthenticationError, ConflictError, NotFoundError


@pytest.fixture
def user_service(mock_user_repo: AsyncMock, mock_password_hasher: MagicMock, mock_token_service: MagicMock) -> UserService:
    """Create a UserService with mocked dependencies."""
    return UserService(mock_user_repo, mock_password_hasher, mock_token_service)


class TestRegister:
    """Tests for UserService.register."""

    @pytest.mark.asyncio
    async def test_register_success(
        self, user_service: UserService, mock_user_repo: AsyncMock, mock_password_hasher: MagicMock, sample_user: UserEntity
    ) -> None:
        """Should create a user with hashed password."""
        mock_user_repo.get_by_email.return_value = None
        mock_password_hasher.hash.return_value = "hashed_password"
        mock_user_repo.create.return_value = sample_user

        result = await user_service.register("test@example.com", "password123", "Test User")

        assert result.email == "test@example.com"
        mock_password_hasher.hash.assert_called_once_with("password123")
        mock_user_repo.create.assert_called_once()

    @pytest.mark.asyncio
    async def test_register_duplicate_email(
        self, user_service: UserService, mock_user_repo: AsyncMock, sample_user: UserEntity
    ) -> None:
        """Should raise ConflictError for duplicate email."""
        mock_user_repo.get_by_email.return_value = sample_user

        with pytest.raises(ConflictError, match="already exists"):
            await user_service.register("test@example.com", "password123", "Test User")


class TestLogin:
    """Tests for UserService.login."""

    @pytest.mark.asyncio
    async def test_login_success(
        self,
        user_service: UserService,
        mock_user_repo: AsyncMock,
        mock_password_hasher: MagicMock,
        mock_token_service: MagicMock,
        sample_user: UserEntity,
    ) -> None:
        """Should return token and user on valid credentials."""
        mock_user_repo.get_by_email.return_value = sample_user
        mock_password_hasher.verify.return_value = True
        mock_token_service.create_token.return_value = "jwt_token_here"

        token, user = await user_service.login("test@example.com", "password123")

        assert token == "jwt_token_here"
        assert user.email == "test@example.com"

    @pytest.mark.asyncio
    async def test_login_invalid_email(
        self, user_service: UserService, mock_user_repo: AsyncMock
    ) -> None:
        """Should raise AuthenticationError for non-existent email."""
        mock_user_repo.get_by_email.return_value = None

        with pytest.raises(AuthenticationError, match="Invalid email or password"):
            await user_service.login("wrong@example.com", "password123")

    @pytest.mark.asyncio
    async def test_login_wrong_password(
        self,
        user_service: UserService,
        mock_user_repo: AsyncMock,
        mock_password_hasher: MagicMock,
        sample_user: UserEntity,
    ) -> None:
        """Should raise AuthenticationError for wrong password."""
        mock_user_repo.get_by_email.return_value = sample_user
        mock_password_hasher.verify.return_value = False

        with pytest.raises(AuthenticationError, match="Invalid email or password"):
            await user_service.login("test@example.com", "wrongpassword")

    @pytest.mark.asyncio
    async def test_login_inactive_user(
        self,
        user_service: UserService,
        mock_user_repo: AsyncMock,
        mock_password_hasher: MagicMock,
        sample_user: UserEntity,
    ) -> None:
        """Should raise AuthenticationError for deactivated account."""
        sample_user.is_active = False
        mock_user_repo.get_by_email.return_value = sample_user
        mock_password_hasher.verify.return_value = True

        with pytest.raises(AuthenticationError, match="deactivated"):
            await user_service.login("test@example.com", "password123")


class TestGetUser:
    """Tests for user retrieval methods."""

    @pytest.mark.asyncio
    async def test_get_by_email_found(
        self, user_service: UserService, mock_user_repo: AsyncMock, sample_user: UserEntity
    ) -> None:
        """Should return user when found."""
        mock_user_repo.get_by_email.return_value = sample_user

        result = await user_service.get_user_by_email("test@example.com")

        assert result.id == 1

    @pytest.mark.asyncio
    async def test_get_by_email_not_found(
        self, user_service: UserService, mock_user_repo: AsyncMock
    ) -> None:
        """Should raise NotFoundError when email not found."""
        mock_user_repo.get_by_email.return_value = None

        with pytest.raises(NotFoundError, match="not found"):
            await user_service.get_user_by_email("missing@example.com")

    @pytest.mark.asyncio
    async def test_get_by_id_found(
        self, user_service: UserService, mock_user_repo: AsyncMock, sample_user: UserEntity
    ) -> None:
        """Should return user when found by ID."""
        mock_user_repo.get_by_id.return_value = sample_user

        result = await user_service.get_user_by_id(1)

        assert result.email == "test@example.com"

    @pytest.mark.asyncio
    async def test_get_by_id_not_found(
        self, user_service: UserService, mock_user_repo: AsyncMock
    ) -> None:
        """Should raise NotFoundError when ID not found."""
        mock_user_repo.get_by_id.return_value = None

        with pytest.raises(NotFoundError, match="not found"):
            await user_service.get_user_by_id(999)
