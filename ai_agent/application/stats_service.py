"""Stats service — provides dashboard statistics and recent activity feeds."""

from __future__ import annotations

from datetime import datetime

from ai_agent.domain.entities import DashboardStats, RecentActivity
from ai_agent.domain.ports.repositories import (
    IAgentRepository,
    IDocumentRepository,
    IMessageRepository,
    ISessionRepository,
)
from ai_agent.infrastructure.logging import get_logger

logger = get_logger(__name__)


class StatsService:
    """Application service for dashboard statistics and activity feeds.

    Aggregates counts across agents, sessions, messages, and documents
    to power user dashboard views.

    Args:
        agent_repo: Agent data persistence port.
        session_repo: Session data persistence port.
        message_repo: Message data persistence port.
        document_repo: Document data persistence port.
    """

    def __init__(
        self,
        agent_repo: IAgentRepository,
        session_repo: ISessionRepository,
        message_repo: IMessageRepository,
        document_repo: IDocumentRepository,
    ) -> None:
        self._agent_repo = agent_repo
        self._session_repo = session_repo
        self._message_repo = message_repo
        self._document_repo = document_repo

    async def get_dashboard_stats(self, user_id: int) -> DashboardStats:
        """Get aggregated dashboard statistics for a user.

        Queries counts of agents, sessions, messages, and documents.

        Args:
            user_id: User's database ID.

        Returns:
            DashboardStats with all counts filled.
        """
        total_agents = await self._agent_repo.count_by_owner(user_id)
        active_agents = await self._agent_repo.count_active_by_owner(user_id)
        total_sessions = await self._session_repo.count_by_user(user_id)
        active_sessions = await self._session_repo.count_active_by_user(user_id)
        total_documents = await self._document_repo.count_by_user(user_id)

        session_ids = await self._session_repo.get_session_ids_by_user(user_id)
        total_messages = await self._message_repo.count_by_user(user_id, session_ids)

        return DashboardStats(
            total_agents=total_agents,
            total_sessions=total_sessions,
            total_messages=total_messages,
            total_documents=total_documents,
            active_agents=active_agents,
            active_sessions=active_sessions,
        )

    async def get_recent_activities(
        self,
        user_id: int,
        limit: int = 10,
    ) -> list[RecentActivity]:
        """Get recent activity feed for a user.

        Combines recent messages and documents into a chronological feed.

        Args:
            user_id: User's database ID.
            limit: Maximum activities to return.

        Returns:
            List of RecentActivity items sorted by time descending.
        """
        activities: list[RecentActivity] = []

        session_ids = await self._session_repo.get_session_ids_by_user(user_id)

        # Recent messages
        if session_ids:
            recent_messages = await self._message_repo.get_recent_messages(
                session_ids, limit=limit
            )
            for msg in recent_messages:
                activities.append(
                    RecentActivity(
                        activity_type="message",
                        description=f"Message in conversation: {msg.content[:80]}...",
                        entity_id=str(msg.id),
                        created_at=msg.created_at,
                    )
                )

        # Recent documents
        documents = await self._document_repo.list_by_user(user_id)
        for doc in documents[:limit]:
            activities.append(
                RecentActivity(
                    activity_type="document",
                    description=f"Uploaded document: {doc.file_name}",
                    entity_id=str(doc.id),
                    created_at=doc.created_at,
                )
            )

        _epoch = datetime.min
        activities.sort(key=lambda a: a.created_at or _epoch, reverse=True)
        return activities[:limit]
