"""Unit tests for ChatService — the core RAG pipeline."""

from __future__ import annotations

from unittest.mock import AsyncMock

import pytest

from ai_agent.application.chat_service import ChatService
from ai_agent.domain.entities import (
    AgentEntity,
    AgentSettingsEntity,
    FeedbackEntity,
    MessageEntity,
    SessionEntity,
    VectorSearchResult,
)
from ai_agent.domain.enums import ConversationRole
from ai_agent.domain.exceptions import NotFoundError
from ai_agent.domain.ports.llm_provider import LLMResponse
from ai_agent.infrastructure.prompt_builder import PromptBuilder


@pytest.fixture
def chat_service(
    mock_session_repo: AsyncMock,
    mock_message_repo: AsyncMock,
    mock_agent_repo: AsyncMock,
    mock_llm_provider: AsyncMock,
    mock_vector_store: AsyncMock,
    mock_embedding_service: AsyncMock,
) -> ChatService:
    """Create a ChatService with mocked dependencies."""
    return ChatService(
        session_repo=mock_session_repo,
        message_repo=mock_message_repo,
        agent_repo=mock_agent_repo,
        llm_provider=mock_llm_provider,
        vector_store=mock_vector_store,
        embedding_service=mock_embedding_service,
        prompt_builder=PromptBuilder(),
    )


class TestSendMessage:
    """Tests for ChatService.send_message (the core pipeline)."""

    @pytest.mark.asyncio
    async def test_send_message_with_rag(
        self,
        chat_service: ChatService,
        mock_session_repo: AsyncMock,
        mock_message_repo: AsyncMock,
        mock_agent_repo: AsyncMock,
        mock_llm_provider: AsyncMock,
        mock_vector_store: AsyncMock,
        mock_embedding_service: AsyncMock,
        sample_session: SessionEntity,
        sample_agent: AgentEntity,
        sample_agent_settings: AgentSettingsEntity,
    ) -> None:
        """Full RAG pipeline should embed, search, and call LLM."""
        # Setup mocks
        mock_session_repo.get_by_session_id.return_value = sample_session
        mock_message_repo.get_conversation_history.return_value = []
        mock_agent_repo.get_settings.return_value = sample_agent_settings
        mock_agent_repo.get_by_id.return_value = sample_agent

        # RAG mocks
        mock_embedding_service.embed_text.return_value = [0.1] * 384
        mock_vector_store.search.return_value = [
            VectorSearchResult(chunk_text="Relevant document text", score=0.9, metadata={}),
        ]

        # LLM mock
        mock_llm_provider.chat_completion.return_value = LLMResponse(
            content="AI response based on context",
            model="gpt-4o",
            usage={"total_tokens": 100},
            finish_reason="stop",
        )

        # Message storage mock
        mock_message_repo.get_next_counter.return_value = 1
        response_msg = MessageEntity(
            id=2,
            session_id=1,
            conversation_id="conv-1",
            role=ConversationRole.ASSISTANT,
            content="AI response based on context",
            counter=2,
        )
        # create is called twice (user msg + assistant msg), return assistant on second call
        mock_message_repo.create.side_effect = [
            MessageEntity(id=1, session_id=1, conversation_id="conv-1", role=ConversationRole.USER, content="What is this?", counter=1),
            response_msg,
        ]

        result = await chat_service.send_message(
            session_id="test-session-uuid",
            conversation_id="conv-1",
            user_message="What is this?",
        )

        # Verify the full pipeline was executed
        assert result.content == "AI response based on context"
        mock_embedding_service.embed_text.assert_called_once_with("What is this?")
        mock_vector_store.search.assert_called_once()
        mock_llm_provider.chat_completion.assert_called_once()
        assert mock_message_repo.create.call_count == 2

    @pytest.mark.asyncio
    async def test_send_message_session_not_found(
        self, chat_service: ChatService, mock_session_repo: AsyncMock
    ) -> None:
        """Should raise NotFoundError for missing session."""
        mock_session_repo.get_by_session_id.return_value = None

        with pytest.raises(NotFoundError, match="Session"):
            await chat_service.send_message("missing", "conv-1", "Hello")

    @pytest.mark.asyncio
    async def test_send_message_without_rag(
        self,
        chat_service: ChatService,
        mock_session_repo: AsyncMock,
        mock_message_repo: AsyncMock,
        mock_agent_repo: AsyncMock,
        mock_llm_provider: AsyncMock,
        mock_embedding_service: AsyncMock,
        sample_session: SessionEntity,
        sample_agent_settings: AgentSettingsEntity,
    ) -> None:
        """Should skip RAG when agent has no data store."""
        sample_agent_settings.has_data_store = False
        mock_session_repo.get_by_session_id.return_value = sample_session
        mock_message_repo.get_conversation_history.return_value = []
        mock_agent_repo.get_settings.return_value = sample_agent_settings

        mock_llm_provider.chat_completion.return_value = LLMResponse(
            content="Simple response", model="gpt-4o", usage={}, finish_reason="stop"
        )
        mock_message_repo.get_next_counter.return_value = 1
        response_msg = MessageEntity(
            id=2, session_id=1, conversation_id="conv-1",
            role=ConversationRole.ASSISTANT, content="Simple response", counter=2,
        )
        mock_message_repo.create.side_effect = [
            MessageEntity(id=1, session_id=1, conversation_id="conv-1", role=ConversationRole.USER, content="Hi", counter=1),
            response_msg,
        ]

        result = await chat_service.send_message("test-session-uuid", "conv-1", "Hi")

        assert result.content == "Simple response"
        mock_embedding_service.embed_text.assert_not_called()


class TestFeedback:
    """Tests for ChatService feedback methods."""

    @pytest.mark.asyncio
    async def test_submit_feedback_success(
        self, chat_service: ChatService, mock_message_repo: AsyncMock, sample_message: MessageEntity
    ) -> None:
        """Should create feedback for existing message."""
        mock_message_repo.get_by_id.return_value = sample_message
        expected = FeedbackEntity(id=1, user_id=1, message_id=1, is_positive=True)
        mock_message_repo.create_feedback.return_value = expected

        result = await chat_service.submit_feedback(1, 1, True)

        assert result.is_positive is True

    @pytest.mark.asyncio
    async def test_submit_feedback_message_not_found(
        self, chat_service: ChatService, mock_message_repo: AsyncMock
    ) -> None:
        """Should raise NotFoundError for missing message."""
        mock_message_repo.get_by_id.return_value = None

        with pytest.raises(NotFoundError, match="Message"):
            await chat_service.submit_feedback(1, 999, True)
