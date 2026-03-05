"""Session service — handles chat session lifecycle management."""

from __future__ import annotations

import uuid

from ai_agent.domain.entities import MessageEntity, SessionEntity
from ai_agent.domain.enums import SessionStatus
from ai_agent.domain.exceptions import AuthorizationError, NotFoundError
from ai_agent.domain.ports.repositories import IMessageRepository, ISessionRepository
from ai_agent.infrastructure.logging import get_logger

logger = get_logger(__name__)


class SessionService:
    """Application service for chat session management.

    Handles creation, listing, retrieval (with messages), and
    status updates for user chat sessions.

    Args:
        session_repo: Session data persistence port.
        message_repo: Message data persistence port.
    """

    def __init__(
        self,
        session_repo: ISessionRepository,
        message_repo: IMessageRepository,
    ) -> None:
        self._session_repo = session_repo
        self._message_repo = message_repo

    async def create(
        self,
        user_id: int,
        agent_id: str,
        title: str = "",
    ) -> SessionEntity:
        """Create a new chat session.

        Generates a UUID as the unique session identifier.

        Args:
            user_id: Owner's user ID.
            agent_id: Associated agent ID.
            title: Optional initial title.

        Returns:
            Created session entity.
        """
        session = SessionEntity(
            user_id=user_id,
            agent_id=agent_id,
            session_id=str(uuid.uuid4()),
            title=title,
            status=SessionStatus.ACTIVE,
        )
        created = await self._session_repo.create(session)
        logger.info("session_created", session_id=created.session_id, user_id=user_id)
        return created

    @staticmethod
    def verify_ownership(session: SessionEntity, user_id: int) -> None:
        """Verify that the given user owns the session.

        Raises:
            AuthorizationError: If the user does not own the session.
        """
        if session.user_id != user_id:
            raise AuthorizationError(
                message="You do not have permission to access this session",
                code="SESSION_ACCESS_DENIED",
            )

    async def get_session(self, session_id: str) -> SessionEntity:
        """Retrieve a session by its string session_id.

        Raises:
            NotFoundError: If session not found.
        """
        session = await self._session_repo.get_by_session_id(session_id)
        if not session:
            raise NotFoundError(
                message=f"Session '{session_id}' not found",
                code="SESSION_NOT_FOUND",
            )
        return session

    async def list_sessions(
        self,
        user_id: int,
        agent_id: str | None = None,
        status: SessionStatus | None = None,
        keyword: str | None = None,
        cursor: str | None = None,
        limit: int = 20,
    ) -> tuple[list[SessionEntity], str | None]:
        """List sessions with optional filters and cursor pagination.

        Args:
            user_id: Owner's user ID.
            agent_id: Optional agent filter.
            status: Optional status filter.
            keyword: Optional title search keyword.
            cursor: Pagination cursor.
            limit: Results per page.

        Returns:
            Tuple of (sessions, next_cursor).
        """
        return await self._session_repo.list_by_user(
            user_id=user_id,
            agent_id=agent_id,
            status=status,
            keyword=keyword,
            cursor=cursor,
            limit=limit,
        )

    async def get_with_messages(
        self,
        session_id: str,
        message_cursor: str | None = None,
        message_limit: int = 50,
    ) -> tuple[SessionEntity, list[MessageEntity], str | None]:
        """Get a session with its paginated messages.

        Args:
            session_id: Unique session identifier.
            message_cursor: Cursor for message pagination.
            message_limit: Max messages per page.

        Returns:
            Tuple of (session, messages, next_message_cursor).

        Raises:
            NotFoundError: If session not found.
        """
        session = await self._session_repo.get_by_session_id(session_id)
        if not session:
            raise NotFoundError(
                message=f"Session '{session_id}' not found",
                code="SESSION_NOT_FOUND",
            )

        messages, next_cursor = await self._message_repo.list_by_session(
            session_id=session.id,  # type: ignore[arg-type]
            cursor=message_cursor,
            limit=message_limit,
        )
        return session, messages, next_cursor

    async def update_status(
        self,
        session_id: str,
        status: SessionStatus,
    ) -> SessionEntity:
        """Update session status.

        Args:
            session_id: Unique session identifier.
            status: New status value.

        Returns:
            Updated session entity.

        Raises:
            NotFoundError: If session not found.
        """
        existing = await self._session_repo.get_by_session_id(session_id)
        if not existing:
            raise NotFoundError(
                message=f"Session '{session_id}' not found",
                code="SESSION_NOT_FOUND",
            )

        updated = await self._session_repo.update_status(session_id, status)
        logger.info("session_status_updated", session_id=session_id, status=status.value)
        return updated
