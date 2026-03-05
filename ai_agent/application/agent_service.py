"""Agent service — handles AI agent CRUD and settings management."""

from __future__ import annotations

import uuid

from ai_agent.domain.entities import AgentEntity, AgentSettingsEntity
from ai_agent.domain.enums import LLMModel, LLMProvider, VectorDBType
from ai_agent.domain.exceptions import AuthorizationError, NotFoundError
from ai_agent.domain.ports.repositories import IAgentRepository
from ai_agent.domain.ports.vector_store import IVectorStore, IEmbeddingService
from ai_agent.infrastructure.logging import get_logger

logger = get_logger(__name__)


class AgentService:
    """Application service for AI agent management.

    Handles agent creation (with optional Milvus collection), listing,
    retrieval, settings updates, and soft deletion.

    Args:
        agent_repo: Agent data persistence port.
        vector_store: Vector database port for collection management.
        embedding_service: Embedding service to get vector dimensions.
    """

    def __init__(
        self,
        agent_repo: IAgentRepository,
        vector_store: IVectorStore,
        embedding_service: IEmbeddingService,
    ) -> None:
        self._agent_repo = agent_repo
        self._vector_store = vector_store
        self._embedding_service = embedding_service

    async def create(
        self,
        name: str,
        description: str,
        owner_id: int,
        create_data_store: bool = False,
        llm_provider: LLMProvider = LLMProvider.OPENAI,
        llm_model: LLMModel = LLMModel.GPT_4O,
        system_prompt: str = "You are a helpful AI assistant.",
    ) -> tuple[AgentEntity, AgentSettingsEntity]:
        """Create a new AI agent with optional vector store.

        Generates a UUID for the agent, persists it, creates default
        settings, and optionally creates a Milvus collection.

        Args:
            name: Agent display name.
            description: Agent description.
            owner_id: Owner's user ID.
            create_data_store: Whether to create a Milvus collection.
            llm_provider: LLM provider to use.
            llm_model: LLM model to use.
            system_prompt: Custom system prompt.

        Returns:
            Tuple of (created AgentEntity, created AgentSettingsEntity).
        """
        agent_id = str(uuid.uuid4())
        vector_store_name = f"agent_{agent_id.replace('-', '_')}" if create_data_store else ""

        agent = AgentEntity(
            id=agent_id,
            name=name,
            description=description,
            owner_id=owner_id,
            vector_store_name=vector_store_name,
        )
        created_agent = await self._agent_repo.create(agent)

        settings = AgentSettingsEntity(
            agent_id=agent_id,
            llm_provider=llm_provider,
            llm_model=llm_model,
            llm_system_prompt=system_prompt,
            has_data_store=create_data_store,
        )
        created_settings = await self._agent_repo.create_settings(settings)

        if create_data_store:
            dimension = self._embedding_service.get_dimension()
            await self._vector_store.create_collection(vector_store_name, dimension)
            logger.info("agent_vector_store_created", agent_id=agent_id, collection=vector_store_name)

        logger.info("agent_created", agent_id=agent_id, name=name, owner_id=owner_id)
        return created_agent, created_settings

    @staticmethod
    def verify_ownership(agent: AgentEntity, user_id: int) -> None:
        """Verify that the given user owns the agent.

        Raises:
            AuthorizationError: If the user does not own the agent.
        """
        if agent.owner_id != user_id:
            raise AuthorizationError(
                message="You do not have permission to access this agent",
                code="AGENT_ACCESS_DENIED",
            )

    async def list_agents(self, user_id: int) -> list[AgentEntity]:
        """List all non-deleted agents for a user.

        Args:
            user_id: Owner's user ID.

        Returns:
            List of agent entities.
        """
        return await self._agent_repo.list_by_owner(user_id)

    async def get_agent(self, agent_id: str) -> AgentEntity:
        """Retrieve a single agent by ID.

        Args:
            agent_id: Agent UUID string.

        Returns:
            The found AgentEntity.

        Raises:
            NotFoundError: If agent not found or deleted.
        """
        agent = await self._agent_repo.get_by_id(agent_id)
        if not agent or agent.deleted:
            raise NotFoundError(
                message=f"Agent '{agent_id}' not found",
                code="AGENT_NOT_FOUND",
            )
        return agent

    async def get_settings(self, agent_id: str) -> AgentSettingsEntity:
        """Retrieve agent settings.

        Args:
            agent_id: Agent UUID string.

        Returns:
            The agent's settings entity.

        Raises:
            NotFoundError: If settings not found.
        """
        settings = await self._agent_repo.get_settings(agent_id)
        if not settings:
            raise NotFoundError(
                message=f"Settings for agent '{agent_id}' not found",
                code="SETTINGS_NOT_FOUND",
            )
        return settings

    async def update_agent(
        self,
        agent_id: str,
        name: str | None = None,
        description: str | None = None,
    ) -> AgentEntity:
        """Update basic agent details.

        Args:
            agent_id: Agent UUID string.
            name: New display name.
            description: New description.

        Returns:
            Updated agent entity.

        Raises:
            NotFoundError: If agent not found.
        """
        agent = await self.get_agent(agent_id)

        if name is not None:
            agent.name = name
        if description is not None:
            agent.description = description

        updated = await self._agent_repo.update(agent)
        logger.info("agent_updated", agent_id=agent_id)
        return updated

    async def update_settings(
        self,
        agent_id: str,
        llm_provider: LLMProvider | None = None,
        llm_model: LLMModel | None = None,
        llm_temperature: float | None = None,
        llm_max_tokens: int | None = None,
        llm_system_prompt: str | None = None,
        llm_json_prompt: bool | None = None,
        preserve_memory: bool | None = None,
        allow_websearch: bool | None = None,
        vector_chunk_size: int | None = None,
        vector_chunk_overlap: int | None = None,
        vector_max_chunks: int | None = None,
        vector_similarity_threshold: float | None = None,
    ) -> AgentSettingsEntity:
        """Update agent LLM and vector store settings.

        Only provided (non-None) fields are updated.

        Args:
            agent_id: Agent UUID string.
            llm_provider: New LLM provider.
            llm_model: New LLM model.
            llm_temperature: New temperature.
            llm_max_tokens: New max tokens.
            llm_system_prompt: New system prompt.
            llm_json_prompt: New JSON mode flag.
            preserve_memory: New memory preservation flag.
            allow_websearch: New web search flag.
            vector_chunk_size: New chunk size.
            vector_chunk_overlap: New chunk overlap.
            vector_max_chunks: New max chunks.
            vector_similarity_threshold: New similarity threshold.

        Returns:
            Updated settings entity.

        Raises:
            NotFoundError: If agent or settings not found.
        """
        current = await self.get_settings(agent_id)

        if llm_provider is not None:
            current.llm_provider = llm_provider
        if llm_model is not None:
            current.llm_model = llm_model
        if llm_temperature is not None:
            current.llm_temperature = llm_temperature
        if llm_max_tokens is not None:
            current.llm_max_tokens = llm_max_tokens
        if llm_system_prompt is not None:
            current.llm_system_prompt = llm_system_prompt
        if llm_json_prompt is not None:
            current.llm_json_prompt = llm_json_prompt
        if preserve_memory is not None:
            current.preserve_memory = preserve_memory
        if allow_websearch is not None:
            current.allow_websearch = allow_websearch
        if vector_chunk_size is not None:
            current.vector_chunk_size = vector_chunk_size
        if vector_chunk_overlap is not None:
            current.vector_chunk_overlap = vector_chunk_overlap
        if vector_max_chunks is not None:
            current.vector_max_chunks = vector_max_chunks
        if vector_similarity_threshold is not None:
            current.vector_similarity_threshold = vector_similarity_threshold

        updated = await self._agent_repo.update_settings(current)
        logger.info("agent_settings_updated", agent_id=agent_id)
        return updated

    async def soft_delete(self, agent_id: str) -> None:
        """Soft-delete an agent and its vector collection.

        Args:
            agent_id: Agent UUID string.

        Raises:
            NotFoundError: If agent not found.
        """
        agent = await self.get_agent(agent_id)

        if agent.vector_store_name:
            try:
                await self._vector_store.delete_collection(agent.vector_store_name)
            except Exception:
                logger.warning("vector_store_delete_failed", agent_id=agent_id)

        await self._agent_repo.soft_delete(agent_id)
        logger.info("agent_deleted", agent_id=agent_id)
