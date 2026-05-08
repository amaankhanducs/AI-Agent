"""Domain entities — pure Python dataclasses representing business objects.

These are intentionally separate from ORM models (infrastructure) and
Pydantic DTOs (API layer) to maintain clean architecture boundaries.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from ai_agent.domain.enums import (
    ConversationRole,
    LLMModel,
    LLMProvider,
    SessionStatus,
    VectorDBType,
)


@dataclass
class UserEntity:
    """Core user business object."""

    id: int | None = None
    email: str = ""
    hashed_password: str = ""
    full_name: str = ""
    is_active: bool = True
    is_superuser: bool = False
    created_at: datetime | None = None
    updated_at: datetime | None = None


@dataclass
class UserSettingsEntity:
    """User-specific display/preference settings."""

    id: int | None = None
    user_id: int = 0
    theme: str = "dark"
    language: str = "en"
    created_at: datetime | None = None
    updated_at: datetime | None = None


@dataclass
class AgentEntity:
    """An AI agent created by a user."""

    id: str = ""
    name: str = ""
    description: str = ""
    owner_id: int = 0
    is_active: bool = True
    deleted: bool = False
    vector_store_name: str = ""
    created_at: datetime | None = None
    updated_at: datetime | None = None


@dataclass
class AgentSettingsEntity:
    """Configuration settings for an AI agent."""

    id: int | None = None
    agent_id: str = ""

    # LLM settings
    llm_provider: LLMProvider = LLMProvider.OPENAI
    llm_model: LLMModel = LLMModel.GPT_4O
    llm_temperature: float = 0.7
    llm_max_tokens: int = 4096
    llm_system_prompt: str = "You are a helpful AI assistant."
    llm_json_prompt: bool = False
    preserve_memory: bool = True
    allow_websearch: bool = False

    # Vector store settings
    vector_db_type: VectorDBType = VectorDBType.MILVUS
    vector_chunk_size: int = 512
    vector_chunk_overlap: int = 50
    vector_embedding_model: str = "all-MiniLM-L6-v2"
    vector_max_chunks: int = 5
    vector_similarity_threshold: float = 0.3
    has_data_store: bool = False

    created_at: datetime | None = None
    updated_at: datetime | None = None


@dataclass
class ApiKeyEntity:
    """Encrypted API key for an LLM provider."""

    id: int | None = None
    agent_settings_id: int = 0
    provider: LLMProvider = LLMProvider.OPENAI
    encrypted_key: str = ""
    last_used: datetime | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None


@dataclass
class SessionEntity:
    """A chat session between a user and an agent."""

    id: int | None = None
    user_id: int = 0
    agent_id: str = ""
    session_id: str = ""
    title: str = ""
    status: SessionStatus = SessionStatus.ACTIVE
    created_at: datetime | None = None
    updated_at: datetime | None = None


@dataclass
class MessageEntity:
    """A single message in a conversation."""

    id: int | None = None
    session_id: int = 0
    agent_id: str | None = None
    conversation_id: str = ""
    role: ConversationRole = ConversationRole.USER
    prompt: str | None = None
    content: str = ""
    counter: int = 0
    created_at: datetime | None = None


@dataclass
class FeedbackEntity:
    """User feedback on an AI-generated message."""

    id: int | None = None
    user_id: int = 0
    message_id: int = 0
    is_positive: bool = True
    created_at: datetime | None = None


@dataclass
class DocumentEntity:
    """An uploaded document associated with an agent."""

    id: int | None = None
    user_id: int = 0
    agent_id: str = ""
    file_name: str = ""
    description: str = ""
    file_path: str = ""
    file_size: int = 0
    mime_type: str = ""
    vectorization_status: str = "not_applicable"
    created_at: datetime | None = None
    updated_at: datetime | None = None
    deleted_at: datetime | None = None


@dataclass
class VectorSearchResult:
    """A single result from a vector similarity search."""

    chunk_text: str = ""
    score: float = 0.0
    metadata: dict[str, str | int | float] = field(default_factory=dict)


@dataclass
class DashboardStats:
    """Aggregated statistics for a user's dashboard."""

    total_agents: int = 0
    total_sessions: int = 0
    total_messages: int = 0
    total_documents: int = 0
    active_agents: int = 0
    active_sessions: int = 0


@dataclass
class RecentActivity:
    """A single item in the user's activity feed."""

    activity_type: str = ""
    description: str = ""
    entity_id: str = ""
    created_at: datetime | None = None


@dataclass
class MCPServerEntity:
    """MCP server configuration for an agent."""

    id: int | None = None
    agent_id: str = ""
    server_name: str = ""
    server_url: str = ""
    tenant_id: str | None = None
    is_connected: bool = False
    created_at: datetime | None = None
    updated_at: datetime | None = None
