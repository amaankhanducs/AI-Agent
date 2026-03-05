"""Agent routes — CRUD and settings management endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from ai_agent.api.deps import get_agent_service, get_current_user
from ai_agent.api.schemas.agent_schemas import (
    AgentResponse,
    AgentSettingsResponse,
    AgentWithSettingsResponse,
    CreateAgentRequest,
    LLMProviderInfo,
    LLMProvidersResponse,
    UpdateAgentRequest,
    UpdateAgentSettingsRequest,
)
from ai_agent.application.agent_service import AgentService
from ai_agent.domain.entities import AgentEntity, AgentSettingsEntity, UserEntity
from ai_agent.domain.enums import PROVIDER_MODELS, LLMModel, LLMProvider

router = APIRouter(tags=["agents"])


@router.get("/llm-providers", response_model=LLMProvidersResponse)
async def list_llm_providers(
    _current_user: UserEntity = Depends(get_current_user),
) -> LLMProvidersResponse:
    """List all supported LLM providers and their models."""
    providers = [
        LLMProviderInfo(
            provider=provider.value,
            models=[m.value for m in models],
        )
        for provider, models in PROVIDER_MODELS.items()
    ]
    return LLMProvidersResponse(providers=providers)


@router.post("/agents", response_model=AgentWithSettingsResponse, status_code=201)
async def create_agent(
    body: CreateAgentRequest,
    current_user: UserEntity = Depends(get_current_user),
    service: AgentService = Depends(get_agent_service),
) -> AgentWithSettingsResponse:
    """Create a new AI agent owned by the authenticated user."""
    agent, agent_settings = await service.create(
        name=body.name,
        description=body.description,
        owner_id=current_user.id,  # type: ignore[arg-type]
        create_data_store=body.create_data_store,
        llm_provider=LLMProvider(body.llm_provider),
        llm_model=LLMModel(body.llm_model),
        system_prompt=body.system_prompt,
    )
    return AgentWithSettingsResponse(
        agent=_to_agent_response(agent),
        settings=_to_settings_response(agent_settings),
    )


@router.get("/agents", response_model=list[AgentResponse])
async def list_agents(
    current_user: UserEntity = Depends(get_current_user),
    service: AgentService = Depends(get_agent_service),
) -> list[AgentResponse]:
    """List the authenticated user's non-deleted agents."""
    agents = await service.list_agents(current_user.id)  # type: ignore[arg-type]
    return [_to_agent_response(a) for a in agents]


@router.get("/agents/{agent_id}", response_model=AgentWithSettingsResponse)
async def get_agent(
    agent_id: str,
    current_user: UserEntity = Depends(get_current_user),
    service: AgentService = Depends(get_agent_service),
) -> AgentWithSettingsResponse:
    """Get a single agent with its settings (must be owned by current user)."""
    agent = await service.get_agent(agent_id)
    service.verify_ownership(agent, current_user.id)  # type: ignore[arg-type]
    agent_settings = await service.get_settings(agent_id)
    return AgentWithSettingsResponse(
        agent=_to_agent_response(agent),
        settings=_to_settings_response(agent_settings),
    )


@router.put("/agents/{agent_id}", response_model=AgentResponse)
async def update_agent(
    agent_id: str,
    body: UpdateAgentRequest,
    current_user: UserEntity = Depends(get_current_user),
    service: AgentService = Depends(get_agent_service),
) -> AgentResponse:
    """Update agent details (name, description)."""
    agent = await service.get_agent(agent_id)
    service.verify_ownership(agent, current_user.id)  # type: ignore[arg-type]
    updated = await service.update_agent(
        agent_id=agent_id,
        name=body.name,
        description=body.description,
    )
    return _to_agent_response(updated)


@router.put("/agents/{agent_id}/settings", response_model=AgentSettingsResponse)
async def update_settings(
    agent_id: str,
    body: UpdateAgentSettingsRequest,
    current_user: UserEntity = Depends(get_current_user),
    service: AgentService = Depends(get_agent_service),
) -> AgentSettingsResponse:
    """Update agent LLM/vector settings."""
    agent = await service.get_agent(agent_id)
    service.verify_ownership(agent, current_user.id)  # type: ignore[arg-type]
    updated = await service.update_settings(
        agent_id=agent_id,
        llm_provider=LLMProvider(body.llm_provider) if body.llm_provider else None,
        llm_model=LLMModel(body.llm_model) if body.llm_model else None,
        llm_temperature=body.llm_temperature,
        llm_max_tokens=body.llm_max_tokens,
        llm_system_prompt=body.llm_system_prompt,
        llm_json_prompt=body.llm_json_prompt,
        preserve_memory=body.preserve_memory,
        allow_websearch=body.allow_websearch,
        vector_chunk_size=body.vector_chunk_size,
        vector_chunk_overlap=body.vector_chunk_overlap,
        vector_max_chunks=body.vector_max_chunks,
        vector_similarity_threshold=body.vector_similarity_threshold,
    )
    return _to_settings_response(updated)


@router.get("/agents/{agent_id}/settings", response_model=AgentSettingsResponse)
async def get_settings(
    agent_id: str,
    current_user: UserEntity = Depends(get_current_user),
    service: AgentService = Depends(get_agent_service),
) -> AgentSettingsResponse:
    """Get agent settings."""
    agent = await service.get_agent(agent_id)
    service.verify_ownership(agent, current_user.id)  # type: ignore[arg-type]
    agent_settings = await service.get_settings(agent_id)
    return _to_settings_response(agent_settings)


@router.delete("/agents/{agent_id}", status_code=204)
async def delete_agent(
    agent_id: str,
    current_user: UserEntity = Depends(get_current_user),
    service: AgentService = Depends(get_agent_service),
) -> None:
    """Soft-delete an agent."""
    agent = await service.get_agent(agent_id)
    service.verify_ownership(agent, current_user.id)  # type: ignore[arg-type]
    await service.soft_delete(agent_id)


# ── Response converters ──────────────────────────────────────────────


def _to_agent_response(agent: AgentEntity) -> AgentResponse:
    """Convert domain entity to API response."""
    return AgentResponse(
        id=agent.id,
        name=agent.name,
        description=agent.description,
        owner_id=agent.owner_id,
        is_active=agent.is_active,
        vector_store_name=agent.vector_store_name,
        created_at=agent.created_at,
        updated_at=agent.updated_at,
    )


def _to_settings_response(settings: AgentSettingsEntity) -> AgentSettingsResponse:
    """Convert domain entity to API response."""
    provider = settings.llm_provider
    model = settings.llm_model
    vdb = settings.vector_db_type
    return AgentSettingsResponse(
        id=settings.id,
        agent_id=settings.agent_id,
        llm_provider=provider.value if hasattr(provider, "value") else str(provider),
        llm_model=model.value if hasattr(model, "value") else str(model),
        llm_temperature=settings.llm_temperature,
        llm_max_tokens=settings.llm_max_tokens,
        llm_system_prompt=settings.llm_system_prompt,
        llm_json_prompt=settings.llm_json_prompt,
        preserve_memory=settings.preserve_memory,
        allow_websearch=settings.allow_websearch,
        vector_db_type=vdb.value if hasattr(vdb, "value") else str(vdb),
        vector_chunk_size=settings.vector_chunk_size,
        vector_chunk_overlap=settings.vector_chunk_overlap,
        vector_embedding_model=settings.vector_embedding_model,
        vector_max_chunks=settings.vector_max_chunks,
        vector_similarity_threshold=settings.vector_similarity_threshold,
        has_data_store=settings.has_data_store,
        created_at=settings.created_at,
        updated_at=settings.updated_at,
    )
