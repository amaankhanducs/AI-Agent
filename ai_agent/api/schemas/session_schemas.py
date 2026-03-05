"""Session API schemas — request/response DTOs for session endpoints."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class CreateSessionRequest(BaseModel):
    """Request body for session creation.

    user_id is derived from the authenticated user's JWT token.
    """

    agent_id: str
    title: str = ""


class SessionResponse(BaseModel):
    """Session data in API responses."""

    id: int | None = None
    user_id: int
    agent_id: str
    session_id: str
    title: str
    status: str
    created_at: datetime | None = None
    updated_at: datetime | None = None


class SessionListResponse(BaseModel):
    """Paginated session list response."""

    sessions: list[SessionResponse]
    next_cursor: str | None = None


class UpdateSessionStatusRequest(BaseModel):
    """Request body for updating session status."""

    status: str = Field(pattern="^(active|archived|deleted)$")
