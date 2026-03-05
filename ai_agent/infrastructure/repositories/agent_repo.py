"""SQLModel implementation of the agent repository port."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import func, select

from ai_agent.domain.entities import AgentEntity, AgentSettingsEntity, ApiKeyEntity
from ai_agent.domain.enums import LLMModel, LLMProvider, VectorDBType
from ai_agent.domain.ports.repositories import IAgentRepository
from ai_agent.infrastructure.models import AIAgent, AIAgentSettings, ApiKey


class SQLAgentRepository(IAgentRepository):
    """PostgreSQL-backed agent repository using SQLModel.

    Args:
        session: Active async database session.
    """

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, agent: AgentEntity) -> AgentEntity:
        """Create a new agent record.

        Args:
            agent: Agent entity to persist.

        Returns:
            Created agent entity with timestamps.
        """
        db_agent = AIAgent(
            id=agent.id,
            name=agent.name,
            description=agent.description,
            owner_id=agent.owner_id,
            is_active=agent.is_active,
            deleted=agent.deleted,
            vector_store_name=agent.vector_store_name,
        )
        self._session.add(db_agent)
        await self._session.flush()
        await self._session.refresh(db_agent)
        return self._to_entity(db_agent)

    async def get_by_id(self, agent_id: str) -> AgentEntity | None:
        """Retrieve an agent by UUID.

        Args:
            agent_id: Agent UUID string.

        Returns:
            Agent entity if found, None otherwise.
        """
        result = await self._session.get(AIAgent, agent_id)
        return self._to_entity(result) if result else None

    async def list_by_owner(self, owner_id: int) -> list[AgentEntity]:
        """List all non-deleted agents for an owner.

        Args:
            owner_id: Owner's user ID.

        Returns:
            List of agent entities.
        """
        stmt = (
            select(AIAgent)
            .where(AIAgent.owner_id == owner_id, AIAgent.deleted == False)  # noqa: E712
            .order_by(AIAgent.created_at.desc())
        )
        result = await self._session.execute(stmt)
        return [self._to_entity(row) for row in result.scalars().all()]

    async def update(self, agent: AgentEntity) -> AgentEntity:
        """Update an existing agent record.

        Args:
            agent: Agent entity with updated fields.

        Returns:
            Updated agent entity.
        """
        db_agent = await self._session.get(AIAgent, agent.id)
        if db_agent:
            db_agent.name = agent.name
            db_agent.description = agent.description
            db_agent.is_active = agent.is_active
            db_agent.vector_store_name = agent.vector_store_name
            db_agent.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
            self._session.add(db_agent)
            await self._session.flush()
            await self._session.refresh(db_agent)
            return self._to_entity(db_agent)
        return agent

    async def soft_delete(self, agent_id: str) -> None:
        """Soft-delete an agent.

        Args:
            agent_id: Agent UUID string.
        """
        db_agent = await self._session.get(AIAgent, agent_id)
        if db_agent:
            db_agent.deleted = True
            db_agent.is_active = False
            db_agent.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
            self._session.add(db_agent)
            await self._session.flush()

    async def get_settings(self, agent_id: str) -> AgentSettingsEntity | None:
        """Retrieve agent settings.

        Args:
            agent_id: Agent UUID string.

        Returns:
            Settings entity if found, None otherwise.
        """
        stmt = select(AIAgentSettings).where(AIAgentSettings.agent_id == agent_id)
        result = await self._session.execute(stmt)
        db_settings = result.scalar_one_or_none()
        return self._settings_to_entity(db_settings) if db_settings else None

    async def create_settings(self, settings: AgentSettingsEntity) -> AgentSettingsEntity:
        """Create agent settings.

        Args:
            settings: Settings entity to persist.

        Returns:
            Created settings entity.
        """
        db_settings = AIAgentSettings(
            agent_id=settings.agent_id,
            llm_provider=settings.llm_provider.value if isinstance(settings.llm_provider, LLMProvider) else settings.llm_provider,
            llm_model=settings.llm_model.value if isinstance(settings.llm_model, LLMModel) else settings.llm_model,
            llm_temperature=settings.llm_temperature,
            llm_max_tokens=settings.llm_max_tokens,
            llm_system_prompt=settings.llm_system_prompt,
            llm_json_prompt=settings.llm_json_prompt,
            preserve_memory=settings.preserve_memory,
            allow_websearch=settings.allow_websearch,
            vector_db_type=settings.vector_db_type.value if isinstance(settings.vector_db_type, VectorDBType) else settings.vector_db_type,
            vector_chunk_size=settings.vector_chunk_size,
            vector_chunk_overlap=settings.vector_chunk_overlap,
            vector_embedding_model=settings.vector_embedding_model,
            vector_max_chunks=settings.vector_max_chunks,
            vector_similarity_threshold=settings.vector_similarity_threshold,
            has_data_store=settings.has_data_store,
        )
        self._session.add(db_settings)
        await self._session.flush()
        await self._session.refresh(db_settings)
        return self._settings_to_entity(db_settings)

    async def update_settings(self, settings: AgentSettingsEntity) -> AgentSettingsEntity:
        """Update agent settings.

        Args:
            settings: Settings entity with updated fields.

        Returns:
            Updated settings entity.
        """
        stmt = select(AIAgentSettings).where(AIAgentSettings.agent_id == settings.agent_id)
        result = await self._session.execute(stmt)
        db_settings = result.scalar_one_or_none()
        if db_settings:
            db_settings.llm_provider = settings.llm_provider.value if isinstance(settings.llm_provider, LLMProvider) else settings.llm_provider
            db_settings.llm_model = settings.llm_model.value if isinstance(settings.llm_model, LLMModel) else settings.llm_model
            db_settings.llm_temperature = settings.llm_temperature
            db_settings.llm_max_tokens = settings.llm_max_tokens
            db_settings.llm_system_prompt = settings.llm_system_prompt
            db_settings.llm_json_prompt = settings.llm_json_prompt
            db_settings.preserve_memory = settings.preserve_memory
            db_settings.allow_websearch = settings.allow_websearch
            db_settings.vector_db_type = settings.vector_db_type.value if isinstance(settings.vector_db_type, VectorDBType) else settings.vector_db_type
            db_settings.vector_chunk_size = settings.vector_chunk_size
            db_settings.vector_chunk_overlap = settings.vector_chunk_overlap
            db_settings.vector_embedding_model = settings.vector_embedding_model
            db_settings.vector_max_chunks = settings.vector_max_chunks
            db_settings.vector_similarity_threshold = settings.vector_similarity_threshold
            db_settings.has_data_store = settings.has_data_store
            db_settings.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
            self._session.add(db_settings)
            await self._session.flush()
            await self._session.refresh(db_settings)
            return self._settings_to_entity(db_settings)
        return settings

    async def get_api_key(self, agent_settings_id: int) -> ApiKeyEntity | None:
        """Retrieve the API key for agent settings.

        Args:
            agent_settings_id: Settings primary key.

        Returns:
            API key entity if found.
        """
        stmt = select(ApiKey).where(ApiKey.agent_settings_id == agent_settings_id)
        result = await self._session.execute(stmt)
        db_key = result.scalar_one_or_none()
        if db_key:
            return ApiKeyEntity(
                id=db_key.id,
                agent_settings_id=db_key.agent_settings_id,
                provider=LLMProvider(db_key.provider),
                encrypted_key=db_key.encrypted_key,
                last_used=db_key.last_used,
                created_at=db_key.created_at,
                updated_at=db_key.updated_at,
            )
        return None

    async def create_api_key(self, api_key: ApiKeyEntity) -> ApiKeyEntity:
        """Store a new encrypted API key.

        Args:
            api_key: API key entity to persist.

        Returns:
            Created API key entity.
        """
        db_key = ApiKey(
            agent_settings_id=api_key.agent_settings_id,
            provider=api_key.provider.value if isinstance(api_key.provider, LLMProvider) else api_key.provider,
            encrypted_key=api_key.encrypted_key,
        )
        self._session.add(db_key)
        await self._session.flush()
        await self._session.refresh(db_key)
        return ApiKeyEntity(
            id=db_key.id,
            agent_settings_id=db_key.agent_settings_id,
            provider=LLMProvider(db_key.provider),
            encrypted_key=db_key.encrypted_key,
            last_used=db_key.last_used,
            created_at=db_key.created_at,
            updated_at=db_key.updated_at,
        )

    async def update_api_key(self, api_key: ApiKeyEntity) -> ApiKeyEntity:
        """Update an existing API key.

        Args:
            api_key: API key entity with updated fields.

        Returns:
            Updated API key entity.
        """
        db_key = await self._session.get(ApiKey, api_key.id)
        if db_key:
            db_key.encrypted_key = api_key.encrypted_key
            db_key.provider = api_key.provider.value if isinstance(api_key.provider, LLMProvider) else api_key.provider
            db_key.last_used = api_key.last_used
            db_key.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
            self._session.add(db_key)
            await self._session.flush()
            await self._session.refresh(db_key)
        return api_key

    async def count_by_owner(self, owner_id: int) -> int:
        """Count non-deleted agents for an owner.

        Args:
            owner_id: Owner's user ID.

        Returns:
            Count of agents.
        """
        stmt = select(func.count()).where(
            AIAgent.owner_id == owner_id,
            AIAgent.deleted == False,  # noqa: E712
        )
        result = await self._session.execute(stmt)
        return result.scalar_one()

    async def count_active_by_owner(self, owner_id: int) -> int:
        """Count active non-deleted agents for an owner.

        Args:
            owner_id: Owner's user ID.

        Returns:
            Count of active agents.
        """
        stmt = select(func.count()).where(
            AIAgent.owner_id == owner_id,
            AIAgent.deleted == False,  # noqa: E712
            AIAgent.is_active == True,  # noqa: E712
        )
        result = await self._session.execute(stmt)
        return result.scalar_one()

    @staticmethod
    def _to_entity(db_agent: AIAgent) -> AgentEntity:
        """Convert ORM model to domain entity."""
        return AgentEntity(
            id=db_agent.id,
            name=db_agent.name,
            description=db_agent.description,
            owner_id=db_agent.owner_id,
            is_active=db_agent.is_active,
            deleted=db_agent.deleted,
            vector_store_name=db_agent.vector_store_name,
            created_at=db_agent.created_at,
            updated_at=db_agent.updated_at,
        )

    @staticmethod
    def _settings_to_entity(db_settings: AIAgentSettings) -> AgentSettingsEntity:
        """Convert ORM settings model to domain entity."""
        return AgentSettingsEntity(
            id=db_settings.id,
            agent_id=db_settings.agent_id,
            llm_provider=LLMProvider(db_settings.llm_provider),
            llm_model=LLMModel(db_settings.llm_model),
            llm_temperature=db_settings.llm_temperature,
            llm_max_tokens=db_settings.llm_max_tokens,
            llm_system_prompt=db_settings.llm_system_prompt,
            llm_json_prompt=db_settings.llm_json_prompt,
            preserve_memory=db_settings.preserve_memory,
            allow_websearch=db_settings.allow_websearch,
            vector_db_type=VectorDBType(db_settings.vector_db_type),
            vector_chunk_size=db_settings.vector_chunk_size,
            vector_chunk_overlap=db_settings.vector_chunk_overlap,
            vector_embedding_model=db_settings.vector_embedding_model,
            vector_max_chunks=db_settings.vector_max_chunks,
            vector_similarity_threshold=db_settings.vector_similarity_threshold,
            has_data_store=db_settings.has_data_store,
            created_at=db_settings.created_at,
            updated_at=db_settings.updated_at,
        )
