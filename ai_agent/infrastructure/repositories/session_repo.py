"""SQLModel implementation of the session repository port."""

from __future__ import annotations

import base64
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import func, select

from ai_agent.domain.entities import SessionEntity
from ai_agent.domain.enums import SessionStatus
from ai_agent.domain.ports.repositories import ISessionRepository
from ai_agent.infrastructure.models import UserSession


class SQLSessionRepository(ISessionRepository):
    """PostgreSQL-backed session repository using SQLModel.

    Implements cursor-based pagination using base64-encoded session IDs.

    Args:
        session: Active async database session.
    """

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, session: SessionEntity) -> SessionEntity:
        """Create a new chat session.

        Args:
            session: Session entity to persist.

        Returns:
            Created session entity with generated ID.
        """
        db_session = UserSession(
            user_id=session.user_id,
            agent_id=session.agent_id,
            session_id=session.session_id,
            title=session.title,
            status=session.status.value if isinstance(session.status, SessionStatus) else session.status,
        )
        self._session.add(db_session)
        await self._session.flush()
        await self._session.refresh(db_session)
        return self._to_entity(db_session)

    async def get_by_id(self, session_id: int) -> SessionEntity | None:
        """Retrieve a session by database primary key.

        Args:
            session_id: The session's database ID.

        Returns:
            Session entity if found.
        """
        result = await self._session.get(UserSession, session_id)
        return self._to_entity(result) if result else None

    async def get_by_session_id(self, session_id: str) -> SessionEntity | None:
        """Retrieve a session by unique string session_id.

        Args:
            session_id: The unique session identifier.

        Returns:
            Session entity if found.
        """
        stmt = select(UserSession).where(UserSession.session_id == session_id)
        result = await self._session.execute(stmt)
        db_session = result.scalar_one_or_none()
        return self._to_entity(db_session) if db_session else None

    async def list_by_user(
        self,
        user_id: int,
        agent_id: str | None = None,
        status: SessionStatus | None = None,
        keyword: str | None = None,
        cursor: str | None = None,
        limit: int = 20,
    ) -> tuple[list[SessionEntity], str | None]:
        """List sessions with optional filters and cursor pagination.

        Uses base64-encoded database ID as cursor for stable pagination.

        Args:
            user_id: Owner's user ID.
            agent_id: Optional agent filter.
            status: Optional status filter.
            keyword: Optional title search keyword.
            cursor: Base64-encoded cursor from previous page.
            limit: Maximum results per page.

        Returns:
            Tuple of (sessions, next_cursor).
        """
        stmt = select(UserSession).where(UserSession.user_id == user_id)

        if agent_id:
            stmt = stmt.where(UserSession.agent_id == agent_id)
        if status:
            status_val = status.value if isinstance(status, SessionStatus) else status
            stmt = stmt.where(UserSession.status == status_val)
        if keyword:
            stmt = stmt.where(UserSession.title.ilike(f"%{keyword}%"))

        if cursor:
            cursor_id = int(base64.b64decode(cursor).decode())
            stmt = stmt.where(UserSession.id < cursor_id)

        stmt = stmt.order_by(UserSession.id.desc()).limit(limit + 1)
        result = await self._session.execute(stmt)
        rows = result.scalars().all()

        sessions = [self._to_entity(row) for row in rows[:limit]]
        next_cursor = None
        if len(rows) > limit:
            last_id = rows[limit - 1].id
            next_cursor = base64.b64encode(str(last_id).encode()).decode()

        return sessions, next_cursor

    async def update_status(self, session_id: str, status: SessionStatus) -> SessionEntity:
        """Update session status.

        Args:
            session_id: The unique session identifier.
            status: New status value.

        Returns:
            Updated session entity.
        """
        stmt = select(UserSession).where(UserSession.session_id == session_id)
        result = await self._session.execute(stmt)
        db_session = result.scalar_one_or_none()
        if db_session:
            db_session.status = status.value if isinstance(status, SessionStatus) else status
            db_session.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
            self._session.add(db_session)
            await self._session.flush()
            await self._session.refresh(db_session)
            return self._to_entity(db_session)
        return SessionEntity()

    async def update_title(self, session_id: str, title: str) -> None:
        """Update session title.

        Args:
            session_id: The unique session identifier.
            title: New title.
        """
        stmt = select(UserSession).where(UserSession.session_id == session_id)
        result = await self._session.execute(stmt)
        db_session = result.scalar_one_or_none()
        if db_session:
            db_session.title = title
            db_session.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
            self._session.add(db_session)
            await self._session.flush()

    async def count_by_user(self, user_id: int) -> int:
        """Count total sessions for a user.

        Args:
            user_id: User's database ID.

        Returns:
            Total session count.
        """
        stmt = select(func.count()).where(UserSession.user_id == user_id)
        result = await self._session.execute(stmt)
        return result.scalar_one()

    async def count_active_by_user(self, user_id: int) -> int:
        """Count active sessions for a user.

        Args:
            user_id: User's database ID.

        Returns:
            Active session count.
        """
        stmt = select(func.count()).where(
            UserSession.user_id == user_id,
            UserSession.status == SessionStatus.ACTIVE.value,
        )
        result = await self._session.execute(stmt)
        return result.scalar_one()

    async def get_session_ids_by_user(self, user_id: int) -> list[int]:
        """Return all database primary-key IDs for a user's sessions.

        Uses a lightweight ID-only query instead of fetching full objects.
        """
        stmt = select(UserSession.id).where(UserSession.user_id == user_id)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    @staticmethod
    def _to_entity(db_session: UserSession) -> SessionEntity:
        """Convert ORM model to domain entity."""
        return SessionEntity(
            id=db_session.id,
            user_id=db_session.user_id,
            agent_id=db_session.agent_id,
            session_id=db_session.session_id,
            title=db_session.title,
            status=SessionStatus(db_session.status),
            created_at=db_session.created_at,
            updated_at=db_session.updated_at,
        )
