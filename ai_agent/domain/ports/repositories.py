"""Repository port interfaces — abstract contracts for data persistence."""

from __future__ import annotations

from abc import ABC, abstractmethod

from ai_agent.domain.entities import (
    AgentEntity,
    AgentSettingsEntity,
    ApiKeyEntity,
    DocumentEntity,
    FeedbackEntity,
    MessageEntity,
    SessionEntity,
    UserEntity,
    UserSettingsEntity,
)
from ai_agent.domain.enums import SessionStatus


class IUserRepository(ABC):
    """Contract for user data persistence operations."""

    @abstractmethod
    async def create(self, user: UserEntity) -> UserEntity:
        """Create a new user and return the persisted entity."""
        ...

    @abstractmethod
    async def get_by_id(self, user_id: int) -> UserEntity | None:
        """Retrieve a user by their primary key."""
        ...

    @abstractmethod
    async def get_by_email(self, email: str) -> UserEntity | None:
        """Retrieve a user by their email address."""
        ...

    @abstractmethod
    async def update(self, user: UserEntity) -> UserEntity:
        """Update an existing user record."""
        ...

    @abstractmethod
    async def get_settings(self, user_id: int) -> UserSettingsEntity | None:
        """Retrieve user-specific settings."""
        ...

    @abstractmethod
    async def create_settings(self, settings: UserSettingsEntity) -> UserSettingsEntity:
        """Create user-specific settings."""
        ...


class IAgentRepository(ABC):
    """Contract for AI agent data persistence operations."""

    @abstractmethod
    async def create(self, agent: AgentEntity) -> AgentEntity:
        """Persist a new agent."""
        ...

    @abstractmethod
    async def get_by_id(self, agent_id: str) -> AgentEntity | None:
        """Retrieve an agent by its UUID string id."""
        ...

    @abstractmethod
    async def list_by_owner(self, owner_id: int) -> list[AgentEntity]:
        """List all non-deleted agents for a given owner."""
        ...

    @abstractmethod
    async def update(self, agent: AgentEntity) -> AgentEntity:
        """Update an existing agent record."""
        ...

    @abstractmethod
    async def soft_delete(self, agent_id: str) -> None:
        """Mark an agent as deleted without removing from database."""
        ...

    @abstractmethod
    async def get_settings(self, agent_id: str) -> AgentSettingsEntity | None:
        """Retrieve agent LLM/vector configuration settings."""
        ...

    @abstractmethod
    async def create_settings(self, settings: AgentSettingsEntity) -> AgentSettingsEntity:
        """Create agent configuration settings."""
        ...

    @abstractmethod
    async def update_settings(self, settings: AgentSettingsEntity) -> AgentSettingsEntity:
        """Update agent configuration settings."""
        ...

    @abstractmethod
    async def get_api_key(self, agent_settings_id: int) -> ApiKeyEntity | None:
        """Retrieve the stored API key for an agent's settings."""
        ...

    @abstractmethod
    async def create_api_key(self, api_key: ApiKeyEntity) -> ApiKeyEntity:
        """Store an encrypted API key for an agent."""
        ...

    @abstractmethod
    async def update_api_key(self, api_key: ApiKeyEntity) -> ApiKeyEntity:
        """Update a stored API key."""
        ...

    @abstractmethod
    async def count_by_owner(self, owner_id: int) -> int:
        """Count total non-deleted agents for a given owner."""
        ...

    @abstractmethod
    async def count_active_by_owner(self, owner_id: int) -> int:
        """Count active non-deleted agents for a given owner."""
        ...


class ISessionRepository(ABC):
    """Contract for chat session data persistence operations."""

    @abstractmethod
    async def create(self, session: SessionEntity) -> SessionEntity:
        """Create a new chat session."""
        ...

    @abstractmethod
    async def get_by_id(self, session_id: int) -> SessionEntity | None:
        """Retrieve a session by its database primary key."""
        ...

    @abstractmethod
    async def get_by_session_id(self, session_id: str) -> SessionEntity | None:
        """Retrieve a session by its unique string session_id."""
        ...

    @abstractmethod
    async def list_by_user(
        self,
        user_id: int,
        agent_id: str | None = None,
        status: SessionStatus | None = None,
        keyword: str | None = None,
        cursor: str | None = None,
        limit: int = 20,
    ) -> tuple[list[SessionEntity], str | None]:
        """List sessions for a user with optional filters and cursor pagination.

        Returns:
            Tuple of (sessions, next_cursor). next_cursor is None if no more.
        """
        ...

    @abstractmethod
    async def update_status(self, session_id: str, status: SessionStatus) -> SessionEntity:
        """Update the status of a chat session."""
        ...

    @abstractmethod
    async def update_title(self, session_id: str, title: str) -> None:
        """Update the title of a chat session."""
        ...

    @abstractmethod
    async def count_by_user(self, user_id: int) -> int:
        """Count total sessions for a user."""
        ...

    @abstractmethod
    async def count_active_by_user(self, user_id: int) -> int:
        """Count active sessions for a user."""
        ...

    @abstractmethod
    async def get_session_ids_by_user(self, user_id: int) -> list[int]:
        """Return all database primary-key IDs for a user's sessions."""
        ...


class IMessageRepository(ABC):
    """Contract for message data persistence operations."""

    @abstractmethod
    async def create(self, message: MessageEntity) -> MessageEntity:
        """Store a new message."""
        ...

    @abstractmethod
    async def get_by_id(self, message_id: int) -> MessageEntity | None:
        """Retrieve a single message by ID."""
        ...

    @abstractmethod
    async def list_by_session(
        self,
        session_id: int,
        cursor: str | None = None,
        limit: int = 50,
    ) -> tuple[list[MessageEntity], str | None]:
        """List messages for a session with cursor pagination."""
        ...

    @abstractmethod
    async def list_by_conversation(
        self,
        conversation_id: str,
        cursor: str | None = None,
        limit: int = 50,
    ) -> tuple[list[MessageEntity], str | None]:
        """List messages for a conversation_id with cursor pagination."""
        ...

    @abstractmethod
    async def get_conversation_history(
        self,
        conversation_id: str,
    ) -> list[MessageEntity]:
        """Get all messages for a conversation in chronological order."""
        ...

    @abstractmethod
    async def get_next_counter(self, conversation_id: str) -> int:
        """Get the next sequential counter value for a conversation."""
        ...

    @abstractmethod
    async def count_by_user(self, user_id: int, session_ids: list[int]) -> int:
        """Count total messages across sessions belonging to a user."""
        ...

    @abstractmethod
    async def create_feedback(self, feedback: FeedbackEntity) -> FeedbackEntity:
        """Store feedback on a message."""
        ...

    @abstractmethod
    async def get_feedback(self, message_id: int) -> FeedbackEntity | None:
        """Retrieve feedback for a message."""
        ...

    @abstractmethod
    async def get_recent_messages(
        self,
        session_ids: list[int],
        limit: int = 10,
    ) -> list[MessageEntity]:
        """Get most recent messages across sessions for activity feed."""
        ...


class IDocumentRepository(ABC):
    """Contract for document data persistence operations."""

    @abstractmethod
    async def create(self, document: DocumentEntity) -> DocumentEntity:
        """Store document metadata."""
        ...

    @abstractmethod
    async def get_by_id(self, document_id: int) -> DocumentEntity | None:
        """Retrieve a document by its ID."""
        ...

    @abstractmethod
    async def list_by_user(
        self,
        user_id: int,
        agent_id: str | None = None,
    ) -> list[DocumentEntity]:
        """List non-deleted documents for a user, optionally filtered by agent."""
        ...

    @abstractmethod
    async def soft_delete(self, document_id: int) -> None:
        """Mark a document as deleted."""
        ...

    @abstractmethod
    async def update_vectorization_status(self, document_id: int, status: str) -> None:
        """Update vectorization status for a document."""
        ...

    @abstractmethod
    async def count_by_user(self, user_id: int) -> int:
        """Count non-deleted documents for a user."""
        ...
