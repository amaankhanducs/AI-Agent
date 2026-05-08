"""API dependency injection — wires services with their infrastructure adapters.

Uses FastAPI's Depends() system to create properly-configured service
instances with all their port dependencies injected via constructor.
"""

from __future__ import annotations

from collections.abc import AsyncGenerator

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from ai_agent.application.agent_service import AgentService
from ai_agent.application.chat_service import ChatService
from ai_agent.application.document_service import DocumentService
from ai_agent.application.mcp_service import MCPService
from ai_agent.application.session_service import SessionService
from ai_agent.application.stats_service import StatsService
from ai_agent.application.user_service import UserService
from ai_agent.domain.entities import UserEntity
from ai_agent.domain.exceptions import AuthenticationError
from ai_agent.infrastructure.adapters.mcp_adapter import MCPAdapter
from ai_agent.infrastructure.adapters.milvus_adapter import MilvusVectorStoreAdapter
from ai_agent.infrastructure.adapters.openai_embedding_adapter import OpenAIEmbeddingAdapter
from ai_agent.infrastructure.adapters.openai_adapter import OpenAIAdapter
from ai_agent.infrastructure.adapters.security_adapter import (
    BcryptPasswordHasher,
    FernetEncryptionService,
    JWTTokenService,
)
from ai_agent.infrastructure.config import get_settings
from ai_agent.infrastructure.database import get_db_session
from ai_agent.infrastructure.logging import get_logger
from ai_agent.infrastructure.prompt_builder import PromptBuilder
from ai_agent.infrastructure.repositories.agent_repo import SQLAgentRepository
from ai_agent.infrastructure.repositories.document_repo import SQLDocumentRepository
from ai_agent.infrastructure.repositories.message_repo import SQLMessageRepository
from ai_agent.infrastructure.repositories.session_repo import SQLSessionRepository
from ai_agent.infrastructure.repositories.user_repo import SQLUserRepository

settings = get_settings()
_deps_logger = get_logger("deps")

# ── Singleton adapters (stateful, reusable) ──────────────────────────
_password_hasher = BcryptPasswordHasher()
_token_service = JWTTokenService(
    secret_key=settings.JWT_SECRET_KEY,
    algorithm=settings.JWT_ALGORITHM,
    default_expire_minutes=settings.JWT_EXPIRE_MINUTES,
)
_encryption_service = FernetEncryptionService(
    secret_key=settings.ENCRYPTION_SECRET_KEY,
    salt=settings.ENCRYPTION_SALT,
)
_openai_adapter = OpenAIAdapter(api_key=settings.OPENAI_API_KEY)
_embedding_adapter = OpenAIEmbeddingAdapter(api_key=settings.OPENAI_API_KEY, model=settings.DEFAULT_EMBEDDING_MODEL)
_milvus_adapter = MilvusVectorStoreAdapter(host=settings.MILVUS_HOST, port=settings.MILVUS_PORT)
_mcp_adapter = MCPAdapter()

# ── Storage adapter: S3 if configured, local fallback otherwise ──────
_PLACEHOLDER_KEYS = {"your-access-key", "your-secret-key", ""}

if settings.AWS_ACCESS_KEY not in _PLACEHOLDER_KEYS and settings.AWS_SECRET_KEY not in _PLACEHOLDER_KEYS:
    from ai_agent.infrastructure.adapters.s3_adapter import S3ObjectStorageAdapter
    _storage_adapter = S3ObjectStorageAdapter(
        access_key=settings.AWS_ACCESS_KEY,
        secret_key=settings.AWS_SECRET_KEY,
        bucket_name=settings.AWS_S3_BUCKET_NAME,
        region=settings.AWS_REGION,
    )
    _deps_logger.info("storage_adapter", backend="s3", bucket=settings.AWS_S3_BUCKET_NAME)
else:
    from ai_agent.infrastructure.adapters.local_storage_adapter import LocalStorageAdapter
    _storage_adapter = LocalStorageAdapter(base_dir="./storage")
    _deps_logger.info("storage_adapter", backend="local", note="AWS keys not configured, using local filesystem")

_prompt_builder = PromptBuilder()


# ── Async DB session dependency ──────────────────────────────────────


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Provide an async database session via FastAPI Depends.

    Yields:
        Active AsyncSession.
    """
    async for session in get_db_session():
        yield session


# ── Authentication dependency ─────────────────────────────────────────

_bearer_scheme = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer_scheme),
    session: AsyncSession = Depends(get_session),
) -> UserEntity:
    """Extract and validate JWT token from the Authorization: Bearer header.

    FastAPI's HTTPBearer scheme handles header parsing and adds the
    'Authorize' button with lock icons to Swagger UI automatically.

    Raises:
        AuthenticationError: If token is invalid, expired, or user not found.
    """
    token = credentials.credentials

    try:
        payload = _token_service.decode_token(token)
    except AuthenticationError:
        raise

    user_id_str = payload.get("sub")
    if not user_id_str:
        raise AuthenticationError(
            message="Token payload missing 'sub' claim",
            code="INVALID_TOKEN",
        )

    try:
        user_id = int(user_id_str)
    except (ValueError, TypeError) as exc:
        raise AuthenticationError(
            message="Token contains invalid user ID",
            code="INVALID_TOKEN",
        ) from exc

    repo = SQLUserRepository(session)
    user = await repo.get_by_id(user_id)
    if not user:
        raise AuthenticationError(
            message="User from token no longer exists",
            code="USER_NOT_FOUND",
        )
    if not user.is_active:
        raise AuthenticationError(
            message="User account is deactivated",
            code="ACCOUNT_DEACTIVATED",
        )

    return user


# ── Service factory functions ────────────────────────────────────────


def get_user_service(
    session: AsyncSession = Depends(get_session),
) -> UserService:
    """Create a UserService with injected dependencies.

    Args:
        session: Database session from DI.

    Returns:
        Configured UserService instance.
    """
    repo = SQLUserRepository(session)
    return UserService(repo, _password_hasher, _token_service)


def get_agent_service(
    session: AsyncSession = Depends(get_session),
) -> AgentService:
    """Create an AgentService with injected dependencies.

    Args:
        session: Database session from DI.

    Returns:
        Configured AgentService instance.
    """
    repo = SQLAgentRepository(session)
    return AgentService(repo, _milvus_adapter, _embedding_adapter)


def get_session_service(
    session: AsyncSession = Depends(get_session),
) -> SessionService:
    """Create a SessionService with injected dependencies.

    Args:
        session: Database session from DI.

    Returns:
        Configured SessionService instance.
    """
    session_repo = SQLSessionRepository(session)
    message_repo = SQLMessageRepository(session)
    return SessionService(session_repo, message_repo)


def get_chat_service(
    session: AsyncSession = Depends(get_session),
) -> ChatService:
    """Create the ChatService with injected dependencies.

    Args:
        session: Database session from DI.

    Returns:
        Configured ChatService instance with full RAG pipeline dependencies.
    """
    session_repo = SQLSessionRepository(session)
    message_repo = SQLMessageRepository(session)
    agent_repo = SQLAgentRepository(session)
    return ChatService(
        session_repo=session_repo,
        message_repo=message_repo,
        agent_repo=agent_repo,
        llm_provider=_openai_adapter,
        vector_store=_milvus_adapter,
        embedding_service=_embedding_adapter,
        prompt_builder=_prompt_builder,
        mcp_provider=_mcp_adapter,
    )


def get_document_service(
    session: AsyncSession = Depends(get_session),
) -> DocumentService:
    """Create a DocumentService with injected dependencies.

    Args:
        session: Database session from DI.

    Returns:
        Configured DocumentService instance.
    """
    document_repo = SQLDocumentRepository(session)
    agent_repo = SQLAgentRepository(session)
    return DocumentService(
        document_repo=document_repo,
        agent_repo=agent_repo,
        object_storage=_storage_adapter,
        vector_store=_milvus_adapter,
        embedding_service=_embedding_adapter,
    )


def get_stats_service(
    session: AsyncSession = Depends(get_session),
) -> StatsService:
    """Create a StatsService with injected dependencies.

    Args:
        session: Database session from DI.

    Returns:
        Configured StatsService instance.
    """
    agent_repo = SQLAgentRepository(session)
    session_repo = SQLSessionRepository(session)
    message_repo = SQLMessageRepository(session)
    document_repo = SQLDocumentRepository(session)
    return StatsService(agent_repo, session_repo, message_repo, document_repo)


def get_mcp_service() -> MCPService:
    """Create an MCPService with injected dependencies.

    Returns:
        Configured MCPService instance.
    """
    return MCPService(_mcp_adapter)
