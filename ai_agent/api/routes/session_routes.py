"""Session routes — chat session lifecycle endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from ai_agent.api.deps import get_current_user, get_session_service
from ai_agent.api.schemas.session_schemas import (
    CreateSessionRequest,
    SessionListResponse,
    SessionResponse,
    UpdateSessionStatusRequest,
)
from ai_agent.application.session_service import SessionService
from ai_agent.domain.entities import SessionEntity, UserEntity
from ai_agent.domain.enums import SessionStatus

router = APIRouter(tags=["sessions"])


@router.post("/session", response_model=SessionResponse, status_code=201)
async def create_session(
    body: CreateSessionRequest,
    current_user: UserEntity = Depends(get_current_user),
    service: SessionService = Depends(get_session_service),
) -> SessionResponse:
    """Create a new chat session for the authenticated user."""
    session = await service.create(
        user_id=current_user.id,  # type: ignore[arg-type]
        agent_id=body.agent_id,
        title=body.title,
    )
    return _to_response(session)


@router.get("/sessions", response_model=SessionListResponse)
async def list_sessions(
    agent_id: str | None = Query(default=None),
    status: str | None = Query(default=None, pattern="^(active|archived|deleted)$"),
    keyword: str | None = Query(default=None),
    cursor: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    current_user: UserEntity = Depends(get_current_user),
    service: SessionService = Depends(get_session_service),
) -> SessionListResponse:
    """List sessions for the authenticated user with optional filters."""
    status_enum = SessionStatus(status) if status else None
    sessions, next_cursor = await service.list_sessions(
        user_id=current_user.id,  # type: ignore[arg-type]
        agent_id=agent_id,
        status=status_enum,
        keyword=keyword,
        cursor=cursor,
        limit=limit,
    )
    return SessionListResponse(
        sessions=[_to_response(s) for s in sessions],
        next_cursor=next_cursor,
    )


@router.get("/session/{session_id}", response_model=dict)
async def get_session_with_messages(
    session_id: str,
    message_cursor: str | None = Query(default=None),
    message_limit: int = Query(default=50, ge=1, le=200),
    current_user: UserEntity = Depends(get_current_user),
    service: SessionService = Depends(get_session_service),
) -> dict:
    """Get a session with its paginated messages."""
    session_entity = await service.get_session(session_id)
    service.verify_ownership(session_entity, current_user.id)  # type: ignore[arg-type]
    session, messages, next_cursor = await service.get_with_messages(
        session_id=session_id,
        message_cursor=message_cursor,
        message_limit=message_limit,
    )
    return {
        "session": _to_response(session).model_dump(),
        "messages": [
            {
                "id": m.id,
                "session_id": m.session_id,
                "agent_id": m.agent_id,
                "conversation_id": m.conversation_id,
                "role": m.role.value if hasattr(m.role, "value") else m.role,
                "prompt": m.prompt,
                "content": m.content,
                "counter": m.counter,
                "created_at": m.created_at.isoformat() if m.created_at else None,
            }
            for m in messages
        ],
        "next_cursor": next_cursor,
    }


@router.patch("/session/{session_id}/status", response_model=SessionResponse)
async def update_status(
    session_id: str,
    body: UpdateSessionStatusRequest,
    current_user: UserEntity = Depends(get_current_user),
    service: SessionService = Depends(get_session_service),
) -> SessionResponse:
    """Update session status."""
    existing = await service.get_session(session_id)
    service.verify_ownership(existing, current_user.id)  # type: ignore[arg-type]
    updated = await service.update_status(
        session_id=session_id,
        status=SessionStatus(body.status),
    )
    return _to_response(updated)


def _to_response(session: SessionEntity) -> SessionResponse:
    """Convert domain entity to API response."""
    status = session.status
    return SessionResponse(
        id=session.id,
        user_id=session.user_id,
        agent_id=session.agent_id,
        session_id=session.session_id,
        title=session.title,
        status=status.value if hasattr(status, "value") else str(status),
        created_at=session.created_at,
        updated_at=session.updated_at,
    )
