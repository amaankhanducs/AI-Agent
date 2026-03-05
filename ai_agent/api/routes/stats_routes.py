"""Stats routes — dashboard statistics and activity feed endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from ai_agent.api.deps import get_current_user, get_stats_service
from ai_agent.api.schemas.stats_schemas import (
    DashboardStatsResponse,
    RecentActivitiesResponse,
    RecentActivityResponse,
)
from ai_agent.application.stats_service import StatsService
from ai_agent.domain.entities import UserEntity

router = APIRouter(tags=["stats"])


@router.get("/stats", response_model=DashboardStatsResponse)
async def get_dashboard_stats(
    current_user: UserEntity = Depends(get_current_user),
    service: StatsService = Depends(get_stats_service),
) -> DashboardStatsResponse:
    """Get aggregated dashboard statistics for the authenticated user."""
    stats = await service.get_dashboard_stats(current_user.id)  # type: ignore[arg-type]
    return DashboardStatsResponse(
        total_agents=stats.total_agents,
        total_sessions=stats.total_sessions,
        total_messages=stats.total_messages,
        total_documents=stats.total_documents,
        active_agents=stats.active_agents,
        active_sessions=stats.active_sessions,
    )


@router.get("/recent-activities", response_model=RecentActivitiesResponse)
async def get_recent_activities(
    limit: int = Query(default=10, ge=1, le=50),
    current_user: UserEntity = Depends(get_current_user),
    service: StatsService = Depends(get_stats_service),
) -> RecentActivitiesResponse:
    """Get recent activity feed for the authenticated user."""
    activities = await service.get_recent_activities(current_user.id, limit)  # type: ignore[arg-type]
    return RecentActivitiesResponse(
        activities=[
            RecentActivityResponse(
                activity_type=a.activity_type,
                description=a.description,
                entity_id=a.entity_id,
                created_at=a.created_at,
            )
            for a in activities
        ]
    )
