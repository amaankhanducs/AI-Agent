"""SQLModel implementation of the message repository port."""

from __future__ import annotations

import base64

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import func, select

from ai_agent.domain.entities import FeedbackEntity, MessageEntity
from ai_agent.domain.enums import ConversationRole
from ai_agent.domain.ports.repositories import IMessageRepository
from ai_agent.infrastructure.models import Message, MessageFeedback


class SQLMessageRepository(IMessageRepository):
    """PostgreSQL-backed message repository using SQLModel.

    Implements cursor-based pagination using base64-encoded message IDs.

    Args:
        session: Active async database session.
    """

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, message: MessageEntity) -> MessageEntity:
        """Store a new message.

        Args:
            message: Message entity to persist.

        Returns:
            Created message entity with generated ID.
        """
        db_message = Message(
            session_id=message.session_id,
            agent_id=message.agent_id,
            conversation_id=message.conversation_id,
            role=message.role.value if isinstance(message.role, ConversationRole) else message.role,
            prompt=message.prompt,
            content=message.content,
            counter=message.counter,
        )
        self._session.add(db_message)
        await self._session.flush()
        await self._session.refresh(db_message)
        return self._to_entity(db_message)

    async def get_by_id(self, message_id: int) -> MessageEntity | None:
        """Retrieve a message by ID.

        Args:
            message_id: Message database ID.

        Returns:
            Message entity if found.
        """
        result = await self._session.get(Message, message_id)
        return self._to_entity(result) if result else None

    async def list_by_session(
        self,
        session_id: int,
        cursor: str | None = None,
        limit: int = 50,
    ) -> tuple[list[MessageEntity], str | None]:
        """List messages for a session with cursor pagination.

        Args:
            session_id: Session database ID.
            cursor: Base64-encoded cursor.
            limit: Maximum results per page.

        Returns:
            Tuple of (messages, next_cursor).
        """
        stmt = select(Message).where(Message.session_id == session_id)

        if cursor:
            cursor_id = int(base64.b64decode(cursor).decode())
            stmt = stmt.where(Message.id > cursor_id)

        stmt = stmt.order_by(Message.id.asc()).limit(limit + 1)
        result = await self._session.execute(stmt)
        rows = result.scalars().all()

        messages = [self._to_entity(row) for row in rows[:limit]]
        next_cursor = None
        if len(rows) > limit:
            last_id = rows[limit - 1].id
            next_cursor = base64.b64encode(str(last_id).encode()).decode()

        return messages, next_cursor

    async def list_by_conversation(
        self,
        conversation_id: str,
        cursor: str | None = None,
        limit: int = 50,
    ) -> tuple[list[MessageEntity], str | None]:
        """List messages for a conversation_id with cursor pagination.

        Args:
            conversation_id: Conversation identifier.
            cursor: Base64-encoded cursor.
            limit: Maximum results per page.

        Returns:
            Tuple of (messages, next_cursor).
        """
        stmt = select(Message).where(Message.conversation_id == conversation_id)

        if cursor:
            cursor_id = int(base64.b64decode(cursor).decode())
            stmt = stmt.where(Message.id > cursor_id)

        stmt = stmt.order_by(Message.id.asc()).limit(limit + 1)
        result = await self._session.execute(stmt)
        rows = result.scalars().all()

        messages = [self._to_entity(row) for row in rows[:limit]]
        next_cursor = None
        if len(rows) > limit:
            last_id = rows[limit - 1].id
            next_cursor = base64.b64encode(str(last_id).encode()).decode()

        return messages, next_cursor

    async def get_conversation_history(
        self,
        conversation_id: str,
    ) -> list[MessageEntity]:
        """Get all messages for a conversation in chronological order.

        Args:
            conversation_id: Conversation identifier.

        Returns:
            All messages ordered by counter ascending.
        """
        stmt = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.counter.asc())
        )
        result = await self._session.execute(stmt)
        return [self._to_entity(row) for row in result.scalars().all()]

    async def get_next_counter(self, conversation_id: str) -> int:
        """Get the next sequential counter for a conversation.

        Args:
            conversation_id: Conversation identifier.

        Returns:
            Next counter value (max + 1, or 1 if no messages).
        """
        stmt = select(func.coalesce(func.max(Message.counter), 0)).where(
            Message.conversation_id == conversation_id
        )
        result = await self._session.execute(stmt)
        current_max: int = result.scalar_one()
        return current_max + 1

    async def count_by_user(self, user_id: int, session_ids: list[int]) -> int:
        """Count total messages across sessions belonging to a user.

        Args:
            user_id: User's database ID (unused but kept for interface).
            session_ids: List of session IDs belonging to the user.

        Returns:
            Total message count.
        """
        if not session_ids:
            return 0
        stmt = select(func.count()).where(Message.session_id.in_(session_ids))
        result = await self._session.execute(stmt)
        return result.scalar_one()

    async def create_feedback(self, feedback: FeedbackEntity) -> FeedbackEntity:
        """Store feedback on a message.

        Args:
            feedback: Feedback entity to persist.

        Returns:
            Created feedback entity.
        """
        db_feedback = MessageFeedback(
            user_id=feedback.user_id,
            message_id=feedback.message_id,
            is_positive=feedback.is_positive,
        )
        self._session.add(db_feedback)
        await self._session.flush()
        await self._session.refresh(db_feedback)
        return FeedbackEntity(
            id=db_feedback.id,
            user_id=db_feedback.user_id,
            message_id=db_feedback.message_id,
            is_positive=db_feedback.is_positive,
            created_at=db_feedback.created_at,
        )

    async def get_feedback(self, message_id: int) -> FeedbackEntity | None:
        """Retrieve feedback for a message.

        Args:
            message_id: Message database ID.

        Returns:
            Feedback entity if found.
        """
        stmt = select(MessageFeedback).where(MessageFeedback.message_id == message_id)
        result = await self._session.execute(stmt)
        db_feedback = result.scalar_one_or_none()
        if db_feedback:
            return FeedbackEntity(
                id=db_feedback.id,
                user_id=db_feedback.user_id,
                message_id=db_feedback.message_id,
                is_positive=db_feedback.is_positive,
                created_at=db_feedback.created_at,
            )
        return None

    async def get_recent_messages(
        self,
        session_ids: list[int],
        limit: int = 10,
    ) -> list[MessageEntity]:
        """Get most recent messages across sessions.

        Args:
            session_ids: Session IDs to search across.
            limit: Maximum messages to return.

        Returns:
            Most recent messages ordered by creation time desc.
        """
        if not session_ids:
            return []
        stmt = (
            select(Message)
            .where(Message.session_id.in_(session_ids))
            .order_by(Message.created_at.desc())
            .limit(limit)
        )
        result = await self._session.execute(stmt)
        return [self._to_entity(row) for row in result.scalars().all()]

    @staticmethod
    def _to_entity(db_message: Message) -> MessageEntity:
        """Convert ORM model to domain entity."""
        return MessageEntity(
            id=db_message.id,
            session_id=db_message.session_id,
            agent_id=db_message.agent_id,
            conversation_id=db_message.conversation_id,
            role=ConversationRole(db_message.role),
            prompt=db_message.prompt,
            content=db_message.content,
            counter=db_message.counter,
            created_at=db_message.created_at,
        )
