"""User routes — registration, login, and user retrieval endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from ai_agent.api.deps import get_current_user, get_user_service
from ai_agent.api.schemas.user_schemas import (
    LoginResponse,
    UserLoginRequest,
    UserRegisterRequest,
    UserResponse,
)
from ai_agent.application.user_service import UserService
from ai_agent.domain.entities import UserEntity

router = APIRouter(tags=["users"])


def _to_user_response(user: UserEntity) -> UserResponse:
    return UserResponse(
        id=user.id,  # type: ignore[arg-type]
        email=user.email,
        full_name=user.full_name,
        is_active=user.is_active,
        is_superuser=user.is_superuser,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(
    body: UserRegisterRequest,
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    """Register a new user account (public endpoint)."""
    user = await service.register(
        email=body.email,
        password=body.password,
        full_name=body.full_name,
    )
    return _to_user_response(user)


@router.post("/login", response_model=LoginResponse)
async def login(
    body: UserLoginRequest,
    service: UserService = Depends(get_user_service),
) -> LoginResponse:
    """Authenticate a user and return a JWT token (public endpoint)."""
    token, user = await service.login(email=body.email, password=body.password)
    return LoginResponse(token=token, user=_to_user_response(user))


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    current_user: UserEntity = Depends(get_current_user),
) -> UserResponse:
    """Get the authenticated user's own profile."""
    return _to_user_response(current_user)
