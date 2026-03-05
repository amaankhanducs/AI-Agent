"""Unit tests for AgentService."""

from __future__ import annotations

from unittest.mock import AsyncMock

import pytest

from ai_agent.application.agent_service import AgentService
from ai_agent.domain.entities import AgentEntity, AgentSettingsEntity
from ai_agent.domain.enums import LLMModel, LLMProvider
from ai_agent.domain.exceptions import NotFoundError


@pytest.fixture
def agent_service(
    mock_agent_repo: AsyncMock, mock_vector_store: AsyncMock, mock_embedding_service: AsyncMock
) -> AgentService:
    """Create an AgentService with mocked dependencies."""
    return AgentService(mock_agent_repo, mock_vector_store, mock_embedding_service)


class TestCreateAgent:
    """Tests for AgentService.create."""

    @pytest.mark.asyncio
    async def test_create_without_data_store(
        self,
        agent_service: AgentService,
        mock_agent_repo: AsyncMock,
        mock_vector_store: AsyncMock,
        sample_agent: AgentEntity,
        sample_agent_settings: AgentSettingsEntity,
    ) -> None:
        """Should create agent without Milvus collection."""
        mock_agent_repo.create.return_value = sample_agent
        mock_agent_repo.create_settings.return_value = sample_agent_settings

        agent, settings = await agent_service.create(
            name="Test Agent", description="Test", owner_id=1
        )

        assert agent.name == "Test Agent"
        mock_vector_store.create_collection.assert_not_called()

    @pytest.mark.asyncio
    async def test_create_with_data_store(
        self,
        agent_service: AgentService,
        mock_agent_repo: AsyncMock,
        mock_vector_store: AsyncMock,
        mock_embedding_service: AsyncMock,
        sample_agent: AgentEntity,
        sample_agent_settings: AgentSettingsEntity,
    ) -> None:
        """Should create agent WITH Milvus collection when requested."""
        mock_agent_repo.create.return_value = sample_agent
        mock_agent_repo.create_settings.return_value = sample_agent_settings
        mock_embedding_service.get_dimension.return_value = 384

        agent, settings = await agent_service.create(
            name="Test Agent", description="Test", owner_id=1, create_data_store=True
        )

        mock_vector_store.create_collection.assert_called_once()
        mock_embedding_service.get_dimension.assert_called_once()


class TestGetAgent:
    """Tests for AgentService.get_agent."""

    @pytest.mark.asyncio
    async def test_get_existing_agent(
        self, agent_service: AgentService, mock_agent_repo: AsyncMock, sample_agent: AgentEntity
    ) -> None:
        """Should return agent when found."""
        mock_agent_repo.get_by_id.return_value = sample_agent

        result = await agent_service.get_agent("test-agent-uuid")

        assert result.id == "test-agent-uuid"

    @pytest.mark.asyncio
    async def test_get_nonexistent_agent(
        self, agent_service: AgentService, mock_agent_repo: AsyncMock
    ) -> None:
        """Should raise NotFoundError for missing agent."""
        mock_agent_repo.get_by_id.return_value = None

        with pytest.raises(NotFoundError, match="not found"):
            await agent_service.get_agent("missing-uuid")

    @pytest.mark.asyncio
    async def test_get_deleted_agent(
        self, agent_service: AgentService, mock_agent_repo: AsyncMock, sample_agent: AgentEntity
    ) -> None:
        """Should raise NotFoundError for deleted agent."""
        sample_agent.deleted = True
        mock_agent_repo.get_by_id.return_value = sample_agent

        with pytest.raises(NotFoundError, match="not found"):
            await agent_service.get_agent("test-agent-uuid")


class TestSoftDelete:
    """Tests for AgentService.soft_delete."""

    @pytest.mark.asyncio
    async def test_soft_delete_with_vector_store(
        self,
        agent_service: AgentService,
        mock_agent_repo: AsyncMock,
        mock_vector_store: AsyncMock,
        sample_agent: AgentEntity,
    ) -> None:
        """Should delete agent and its Milvus collection."""
        mock_agent_repo.get_by_id.return_value = sample_agent

        await agent_service.soft_delete("test-agent-uuid")

        mock_vector_store.delete_collection.assert_called_once()
        mock_agent_repo.soft_delete.assert_called_once_with("test-agent-uuid")
