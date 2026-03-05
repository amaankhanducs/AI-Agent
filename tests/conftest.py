"""Test configuration and shared fixtures.

Provides reusable pytest fixtures for unit tests including
mock services, test entities, and async test helpers.
"""

from __future__ import annotations

from datetime import datetime
from unittest.mock import AsyncMock, MagicMock

import pytest

from ai_agent.domain.entities import (
    AgentEntity,
    AgentSettingsEntity,
    DocumentEntity,
    FeedbackEntity,
    MessageEntity,
    SessionEntity,
    UserEntity,
)
from ai_agent.domain.enums import ConversationRole, LLMModel, LLMProvider, SessionStatus


# ── Entity Fixtures ──────────────────────────────────────────────────


@pytest.fixture
def sample_user() -> UserEntity:
    """A pre-built user entity for testing."""
    return UserEntity(
        id=1,
        email="test@example.com",
        hashed_password="$2b$12$hashedpasswordhere",
        full_name="Test User",
        is_active=True,
        is_superuser=False,
        created_at=datetime(2024, 1, 1),
        updated_at=datetime(2024, 1, 1),
    )


@pytest.fixture
def sample_agent() -> AgentEntity:
    """A pre-built agent entity for testing."""
    return AgentEntity(
        id="test-agent-uuid",
        name="Test Agent",
        description="A test agent",
        owner_id=1,
        is_active=True,
        deleted=False,
        vector_store_name="agent_test_agent_uuid",
        created_at=datetime(2024, 1, 1),
        updated_at=datetime(2024, 1, 1),
    )


@pytest.fixture
def sample_agent_settings() -> AgentSettingsEntity:
    """Pre-built agent settings for testing."""
    return AgentSettingsEntity(
        id=1,
        agent_id="test-agent-uuid",
        llm_provider=LLMProvider.OPENAI,
        llm_model=LLMModel.GPT_4O,
        llm_temperature=0.7,
        llm_max_tokens=4096,
        llm_system_prompt="You are a helpful AI assistant.",
        has_data_store=True,
    )


@pytest.fixture
def sample_session() -> SessionEntity:
    """A pre-built session entity for testing."""
    return SessionEntity(
        id=1,
        user_id=1,
        agent_id="test-agent-uuid",
        session_id="test-session-uuid",
        title="Test Session",
        status=SessionStatus.ACTIVE,
        created_at=datetime(2024, 1, 1),
    )


@pytest.fixture
def sample_message() -> MessageEntity:
    """A pre-built message entity for testing."""
    return MessageEntity(
        id=1,
        session_id=1,
        agent_id="test-agent-uuid",
        conversation_id="test-conv-uuid",
        role=ConversationRole.ASSISTANT,
        content="Hello! How can I help?",
        counter=1,
        created_at=datetime(2024, 1, 1),
    )


@pytest.fixture
def sample_document() -> DocumentEntity:
    """A pre-built document entity for testing."""
    return DocumentEntity(
        id=1,
        user_id=1,
        agent_id="test-agent-uuid",
        file_name="test.pdf",
        description="Test document",
        file_path="documents/1/test-agent-uuid/random/test.pdf",
        file_size=1024,
        mime_type="application/pdf",
        created_at=datetime(2024, 1, 1),
    )


# ── Mock Port Fixtures ──────────────────────────────────────────────


@pytest.fixture
def mock_user_repo() -> AsyncMock:
    """Mocked user repository."""
    return AsyncMock()


@pytest.fixture
def mock_agent_repo() -> AsyncMock:
    """Mocked agent repository."""
    return AsyncMock()


@pytest.fixture
def mock_session_repo() -> AsyncMock:
    """Mocked session repository."""
    return AsyncMock()


@pytest.fixture
def mock_message_repo() -> AsyncMock:
    """Mocked message repository."""
    return AsyncMock()


@pytest.fixture
def mock_document_repo() -> AsyncMock:
    """Mocked document repository."""
    return AsyncMock()


@pytest.fixture
def mock_password_hasher() -> MagicMock:
    """Mocked password hasher (sync methods)."""
    return MagicMock()


@pytest.fixture
def mock_token_service() -> MagicMock:
    """Mocked token service (sync methods)."""
    return MagicMock()


@pytest.fixture
def mock_llm_provider() -> AsyncMock:
    """Mocked LLM provider."""
    return AsyncMock()


@pytest.fixture
def mock_vector_store() -> AsyncMock:
    """Mocked vector store."""
    return AsyncMock()


@pytest.fixture
def mock_embedding_service() -> AsyncMock:
    """Mocked embedding service."""
    return AsyncMock()


@pytest.fixture
def mock_object_storage() -> AsyncMock:
    """Mocked object storage (S3)."""
    return AsyncMock()
