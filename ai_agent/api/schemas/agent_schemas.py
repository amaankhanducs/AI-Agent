"""Agent API schemas — request/response DTOs for agent endpoints."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class CreateAgentRequest(BaseModel):
    """Request body for creating a new agent.

    owner_id is derived from the authenticated user's JWT token.
    """

    name: str = Field(..., min_length=1, max_length=100)
    description: str = Field(..., max_length=500)
    create_data_store: bool = False
    llm_provider: str = "openai"
    llm_model: str = "gpt-4o"
    system_prompt: str = "You are a helpful AI assistant."


class UpdateAgentRequest(BaseModel):
    """Request body for updating basic agent details."""

    name: str | None = Field(None, min_length=1, max_length=100)
    description: str | None = Field(None, max_length=500)


class AgentResponse(BaseModel):
    """Agent data in API responses."""

    id: str
    name: str
    description: str
    owner_id: int
    is_active: bool
    vector_store_name: str
    created_at: datetime | None = None
    updated_at: datetime | None = None


class AgentSettingsResponse(BaseModel):
    """Agent settings data in API responses."""

    id: int | None = None
    agent_id: str
    llm_provider: str
    llm_model: str
    llm_temperature: float
    llm_max_tokens: int
    llm_system_prompt: str
    llm_json_prompt: bool
    preserve_memory: bool
    allow_websearch: bool
    vector_db_type: str
    vector_chunk_size: int
    vector_chunk_overlap: int
    vector_embedding_model: str
    vector_max_chunks: int
    vector_similarity_threshold: float
    has_data_store: bool
    created_at: datetime | None = None
    updated_at: datetime | None = None


class UpdateAgentSettingsRequest(BaseModel):
    """Request body for updating agent settings. All fields optional."""

    llm_provider: str | None = None
    llm_model: str | None = None
    llm_temperature: float | None = Field(default=None, ge=0.0, le=2.0)
    llm_max_tokens: int | None = Field(default=None, ge=1, le=128000)
    llm_system_prompt: str | None = None
    llm_json_prompt: bool | None = None
    preserve_memory: bool | None = None
    allow_websearch: bool | None = None
    vector_chunk_size: int | None = Field(default=None, ge=100, le=4000)
    vector_chunk_overlap: int | None = Field(default=None, ge=0, le=500)
    vector_max_chunks: int | None = Field(default=None, ge=1, le=20)
    vector_similarity_threshold: float | None = Field(default=None, ge=0.0, le=1.0)


class AgentWithSettingsResponse(BaseModel):
    """Agent with its settings in API responses."""

    agent: AgentResponse
    settings: AgentSettingsResponse


class LLMProviderInfo(BaseModel):
    """LLM provider information."""

    provider: str
    models: list[str]


class LLMProvidersResponse(BaseModel):
    """Response listing all available LLM providers and models."""

    providers: list[LLMProviderInfo]
