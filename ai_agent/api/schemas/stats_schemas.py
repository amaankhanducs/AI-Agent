"""Stats API schemas — request/response DTOs for stats endpoints."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class DashboardStatsResponse(BaseModel):
    """Dashboard statistics response."""

    total_agents: int
    total_sessions: int
    total_messages: int
    total_documents: int
    active_agents: int
    active_sessions: int


class RecentActivityResponse(BaseModel):
    """Single activity item in the feed."""

    activity_type: str
    description: str
    entity_id: str
    created_at: datetime | None = None


class RecentActivitiesResponse(BaseModel):
    """Response with list of recent activities."""

    activities: list[RecentActivityResponse]
