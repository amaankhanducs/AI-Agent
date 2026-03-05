"""Unit tests for domain entities and enums."""

from __future__ import annotations

from ai_agent.domain.entities import (
    AgentEntity,
    AgentSettingsEntity,
    DashboardStats,
    UserEntity,
    VectorSearchResult,
)
from ai_agent.domain.enums import (
    PROVIDER_MODELS,
    ConversationRole,
    LLMModel,
    LLMProvider,
    SessionStatus,
    VectorDBType,
)
from ai_agent.domain.exceptions import (
    AppError,
    AuthenticationError,
    ConflictError,
    NotFoundError,
    ValidationError,
)


class TestEnums:
    """Tests for domain enumerations."""

    def test_session_status_values(self) -> None:
        """SessionStatus should have expected values."""
        assert SessionStatus.ACTIVE.value == "active"
        assert SessionStatus.ARCHIVED.value == "archived"
        assert SessionStatus.DELETED.value == "deleted"

    def test_conversation_roles(self) -> None:
        """ConversationRole should cover system/user/assistant."""
        assert ConversationRole.SYSTEM.value == "system"
        assert ConversationRole.USER.value == "user"
        assert ConversationRole.ASSISTANT.value == "assistant"

    def test_llm_providers(self) -> None:
        """LLMProvider should include OpenAI."""
        assert LLMProvider.OPENAI.value == "openai"

    def test_provider_models_mapping(self) -> None:
        """PROVIDER_MODELS should map OpenAI to its models."""
        openai_models = PROVIDER_MODELS[LLMProvider.OPENAI]
        assert LLMModel.GPT_4O in openai_models

    def test_vector_db_type(self) -> None:
        """VectorDBType should default to Milvus."""
        assert VectorDBType.MILVUS.value == "milvus"


class TestEntities:
    """Tests for domain entity dataclasses."""

    def test_user_entity_defaults(self) -> None:
        """UserEntity should have sane defaults."""
        user = UserEntity(email="a@b.com", hashed_password="hash")
        assert user.is_active is True
        assert user.is_superuser is False
        assert user.id is None

    def test_agent_settings_defaults(self) -> None:
        """AgentSettingsEntity should have production defaults."""
        settings = AgentSettingsEntity()
        assert settings.llm_temperature == 0.7
        assert settings.llm_max_tokens == 4096
        assert settings.vector_chunk_size == 512
        assert settings.has_data_store is False

    def test_vector_search_result(self) -> None:
        """VectorSearchResult should store chunk and score."""
        result = VectorSearchResult(chunk_text="hello", score=0.95)
        assert result.score == 0.95
        assert result.metadata == {}

    def test_dashboard_stats_defaults(self) -> None:
        """DashboardStats should default to zeros."""
        stats = DashboardStats()
        assert stats.total_agents == 0
        assert stats.active_sessions == 0


class TestExceptions:
    """Tests for domain exception hierarchy."""

    def test_app_error_base(self) -> None:
        """AppError should carry message and code."""
        err = AppError(message="test", code="TEST")
        assert str(err) == "test"
        assert err.code == "TEST"

    def test_not_found_error(self) -> None:
        """NotFoundError should be an AppError subclass."""
        err = NotFoundError(message="not found", code="NF")
        assert isinstance(err, AppError)

    def test_authentication_error(self) -> None:
        """AuthenticationError should carry default code."""
        err = AuthenticationError(message="bad creds")
        assert isinstance(err, AppError)

    def test_conflict_error(self) -> None:
        """ConflictError should be an AppError subclass."""
        err = ConflictError(message="exists", code="DUPLICATE")
        assert isinstance(err, AppError)

    def test_validation_error(self) -> None:
        """ValidationError should be an AppError subclass."""
        err = ValidationError(message="invalid", code="VAL")
        assert isinstance(err, AppError)
