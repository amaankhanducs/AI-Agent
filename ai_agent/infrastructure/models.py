"""SQLModel ORM table definitions — maps to PostgreSQL schema.

This module defines all 9 database tables as SQLModel classes. These are
infrastructure concerns and are intentionally separate from domain entities.
"""

from datetime import datetime, timezone
from typing import Optional

from sqlmodel import Field, Relationship, SQLModel


def _utc_now() -> datetime:
    """Return the current UTC datetime for default timestamps.

    Returns timezone-naive datetime to match PostgreSQL's
    TIMESTAMP WITHOUT TIME ZONE column type.
    """
    return datetime.now(timezone.utc).replace(tzinfo=None)


# ─────────────────────────────────────────────────────────────────────
# 1. Users
# ─────────────────────────────────────────────────────────────────────


class User(SQLModel, table=True):
    """User account table."""

    __tablename__ = "users"

    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, index=True, max_length=320)
    hashed_password: str = Field(max_length=256)
    full_name: str = Field(default="", max_length=256)
    is_active: bool = Field(default=True)
    is_superuser: bool = Field(default=False)
    created_at: datetime = Field(default_factory=_utc_now)
    updated_at: datetime = Field(default_factory=_utc_now)

    # Relationships
    settings: Optional["UserSettings"] = Relationship(back_populates="user")
    agents: list["AIAgent"] = Relationship(back_populates="owner")
    sessions: list["UserSession"] = Relationship(back_populates="user")
    feedbacks: list["MessageFeedback"] = Relationship(back_populates="user")
    documents: list["Document"] = Relationship(back_populates="user")


# ─────────────────────────────────────────────────────────────────────
# 2. User Settings
# ─────────────────────────────────────────────────────────────────────


class UserSettings(SQLModel, table=True):
    """User-specific display and preference settings."""

    __tablename__ = "user_settings"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", unique=True, index=True)
    theme: str = Field(default="dark", max_length=50)
    language: str = Field(default="en", max_length=10)
    created_at: datetime = Field(default_factory=_utc_now)
    updated_at: datetime = Field(default_factory=_utc_now)

    # Relationships
    user: Optional["User"] = Relationship(back_populates="settings")


# ─────────────────────────────────────────────────────────────────────
# 3. AI Agents
# ─────────────────────────────────────────────────────────────────────


class AIAgent(SQLModel, table=True):
    """An AI agent created by a user."""

    __tablename__ = "ai_agents"

    id: str = Field(primary_key=True, max_length=36)
    name: str = Field(max_length=256)
    description: str = Field(default="", max_length=1024)
    owner_id: int = Field(foreign_key="users.id", index=True)
    is_active: bool = Field(default=True)
    deleted: bool = Field(default=False)
    vector_store_name: str = Field(default="", max_length=256)
    created_at: datetime = Field(default_factory=_utc_now)
    updated_at: datetime = Field(default_factory=_utc_now)

    # Relationships
    owner: Optional["User"] = Relationship(back_populates="agents")
    settings: Optional["AIAgentSettings"] = Relationship(back_populates="agent")
    sessions: list["UserSession"] = Relationship(back_populates="agent")
    messages: list["Message"] = Relationship(back_populates="agent")
    documents: list["Document"] = Relationship(back_populates="agent")


# ─────────────────────────────────────────────────────────────────────
# 4. AI Agent Settings
# ─────────────────────────────────────────────────────────────────────


class AIAgentSettings(SQLModel, table=True):
    """Configuration for an AI agent — LLM and vector store settings."""

    __tablename__ = "ai_agent_settings"

    id: Optional[int] = Field(default=None, primary_key=True)
    agent_id: str = Field(foreign_key="ai_agents.id", unique=True, index=True)

    # LLM settings
    llm_provider: str = Field(default="openai", max_length=50)
    llm_model: str = Field(default="gpt-4o", max_length=100)
    llm_temperature: float = Field(default=0.7)
    llm_max_tokens: int = Field(default=4096)
    llm_system_prompt: str = Field(
        default="You are a helpful AI assistant.",
        max_length=4096,
    )
    llm_json_prompt: bool = Field(default=False)
    preserve_memory: bool = Field(default=True)
    allow_websearch: bool = Field(default=False)

    # Vector store settings
    vector_db_type: str = Field(default="milvus", max_length=50)
    vector_chunk_size: int = Field(default=512)
    vector_chunk_overlap: int = Field(default=50)
    vector_embedding_model: str = Field(default="all-MiniLM-L6-v2", max_length=100)
    vector_max_chunks: int = Field(default=5)
    vector_similarity_threshold: float = Field(default=0.7)
    has_data_store: bool = Field(default=False)

    created_at: datetime = Field(default_factory=_utc_now)
    updated_at: datetime = Field(default_factory=_utc_now)

    # Relationships
    agent: Optional["AIAgent"] = Relationship(back_populates="settings")
    api_keys: list["ApiKey"] = Relationship(back_populates="agent_settings")


# ─────────────────────────────────────────────────────────────────────
# 5. API Keys
# ─────────────────────────────────────────────────────────────────────


class ApiKey(SQLModel, table=True):
    """Encrypted API key for an LLM provider."""

    __tablename__ = "api_keys"

    id: Optional[int] = Field(default=None, primary_key=True)
    agent_settings_id: int = Field(foreign_key="ai_agent_settings.id", index=True)
    provider: str = Field(max_length=50)
    encrypted_key: str = Field(default="")
    last_used: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=_utc_now)
    updated_at: datetime = Field(default_factory=_utc_now)

    # Relationships
    agent_settings: Optional["AIAgentSettings"] = Relationship(back_populates="api_keys")


# ─────────────────────────────────────────────────────────────────────
# 6. User Sessions
# ─────────────────────────────────────────────────────────────────────


class UserSession(SQLModel, table=True):
    """A chat session between a user and an AI agent."""

    __tablename__ = "user_sessions"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    agent_id: str = Field(foreign_key="ai_agents.id", index=True)
    session_id: str = Field(unique=True, index=True, max_length=36)
    title: str = Field(default="", max_length=256)
    status: str = Field(default="active", max_length=20)
    created_at: datetime = Field(default_factory=_utc_now)
    updated_at: datetime = Field(default_factory=_utc_now)

    # Relationships
    user: Optional["User"] = Relationship(back_populates="sessions")
    agent: Optional["AIAgent"] = Relationship(back_populates="sessions")
    messages: list["Message"] = Relationship(back_populates="session")


# ─────────────────────────────────────────────────────────────────────
# 7. Messages
# ─────────────────────────────────────────────────────────────────────


class Message(SQLModel, table=True):
    """A single message in a conversation."""

    __tablename__ = "messages"

    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: int = Field(foreign_key="user_sessions.id", index=True)
    agent_id: Optional[str] = Field(default=None, foreign_key="ai_agents.id", nullable=True)
    conversation_id: str = Field(index=True, max_length=36)
    role: str = Field(max_length=20)
    prompt: Optional[str] = Field(default=None, max_length=4096, nullable=True)
    content: str = Field(default="")
    counter: int = Field(default=0)
    created_at: datetime = Field(default_factory=_utc_now)

    # Relationships
    session: Optional["UserSession"] = Relationship(back_populates="messages")
    agent: Optional["AIAgent"] = Relationship(back_populates="messages")
    feedbacks: list["MessageFeedback"] = Relationship(back_populates="message")


# ─────────────────────────────────────────────────────────────────────
# 8. Message Feedbacks
# ─────────────────────────────────────────────────────────────────────


class MessageFeedback(SQLModel, table=True):
    """User feedback on an AI-generated message."""

    __tablename__ = "message_feedbacks"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    message_id: int = Field(foreign_key="messages.id", index=True)
    is_positive: bool = Field(default=True)
    created_at: datetime = Field(default_factory=_utc_now)

    # Relationships
    user: Optional["User"] = Relationship(back_populates="feedbacks")
    message: Optional["Message"] = Relationship(back_populates="feedbacks")


# ─────────────────────────────────────────────────────────────────────
# 9. Documents
# ─────────────────────────────────────────────────────────────────────


class Document(SQLModel, table=True):
    """Uploaded document associated with an AI agent for RAG."""

    __tablename__ = "documents"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", index=True)
    agent_id: str = Field(foreign_key="ai_agents.id", index=True)
    file_name: str = Field(max_length=512)
    description: str = Field(default="", max_length=1024)
    file_path: str = Field(max_length=1024)
    file_size: int = Field(default=0)
    mime_type: str = Field(max_length=128)
    vectorization_status: str = Field(default="not_applicable", max_length=32)
    created_at: datetime = Field(default_factory=_utc_now)
    updated_at: datetime = Field(default_factory=_utc_now)
    deleted_at: Optional[datetime] = Field(default=None, nullable=True)

    # Relationships
    user: Optional["User"] = Relationship(back_populates="documents")
    agent: Optional["AIAgent"] = Relationship(back_populates="documents")


# ─────────────────────────────────────────────────────────────────────
# Alias exports for repository imports
# ─────────────────────────────────────────────────────────────────────

UserModel = User
UserSettingsModel = UserSettings
AgentModel = AIAgent
AgentSettingsModel = AIAgentSettings
AgentApiKeyModel = ApiKey
SessionModel = UserSession
MessageModel = Message
FeedbackModel = MessageFeedback
DocumentModel = Document
