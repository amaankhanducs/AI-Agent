"""Message routes — chat messaging and feedback endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query

from ai_agent.api.deps import get_chat_service, get_current_user
from ai_agent.api.schemas.message_schemas import (
    ConversationResponse,
    FeedbackResponse,
    MessageResponse,
    RagSource,
    SendMessageRequest,
    SubmitFeedbackRequest,
)
from ai_agent.application.chat_service import ChatService
from ai_agent.domain.entities import UserEntity

router = APIRouter(tags=["messages"])


@router.post("/message/send-message", response_model=MessageResponse)
async def send_message(
    body: SendMessageRequest,
    current_user: UserEntity = Depends(get_current_user),
    service: ChatService = Depends(get_chat_service),
) -> MessageResponse:
    """Send a message and get AI response (core chat endpoint).

    Triggers the full RAG pipeline: embedding -> vector search ->
    prompt assembly -> LLM completion.
    """
    response = await service.send_message(
        session_id=body.session_id,
        conversation_id=body.conversation_id,
        user_message=body.message,
        user_id=current_user.id,  # type: ignore[arg-type]
    )
    return _to_message_response(response)


@router.get("/conversation/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: str,
    cursor: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    _current_user: UserEntity = Depends(get_current_user),
    service: ChatService = Depends(get_chat_service),
) -> ConversationResponse:
    """Get conversation messages with cursor pagination."""
    messages, next_cursor = await service.get_conversation(
        conversation_id=conversation_id,
        cursor=cursor,
        limit=limit,
    )
    return ConversationResponse(
        messages=[_to_message_response(m) for m in messages],
        next_cursor=next_cursor,
    )


@router.post("/message/feedback", response_model=FeedbackResponse, status_code=201)
async def submit_feedback(
    body: SubmitFeedbackRequest,
    current_user: UserEntity = Depends(get_current_user),
    service: ChatService = Depends(get_chat_service),
) -> FeedbackResponse:
    """Submit feedback (thumbs up/down) on a message."""
    feedback = await service.submit_feedback(
        user_id=current_user.id,  # type: ignore[arg-type]
        message_id=body.message_id,
        is_positive=body.is_positive,
    )
    return FeedbackResponse(
        id=feedback.id,
        user_id=feedback.user_id,
        message_id=feedback.message_id,
        is_positive=feedback.is_positive,
        created_at=feedback.created_at,
    )


@router.get("/message/feedback/{message_id}", response_model=FeedbackResponse | None)
async def get_feedback(
    message_id: int,
    _current_user: UserEntity = Depends(get_current_user),
    service: ChatService = Depends(get_chat_service),
) -> FeedbackResponse | None:
    """Get feedback for a specific message."""
    feedback = await service.get_feedback(message_id)
    if feedback:
        return FeedbackResponse(
            id=feedback.id,
            user_id=feedback.user_id,
            message_id=feedback.message_id,
            is_positive=feedback.is_positive,
            created_at=feedback.created_at,
        )
    return None


def _to_message_response(msg: object) -> MessageResponse:
    rag_used = bool(getattr(msg, "_rag_used", False))
    rag_sources_raw = getattr(msg, "_rag_sources", None)
    rag_sources: list[RagSource] = []
    if isinstance(rag_sources_raw, list):
        for r in rag_sources_raw:
            metadata = getattr(r, "metadata", {}) or {}
            source = metadata.get("source") if isinstance(metadata, dict) else None
            doc_id_raw = metadata.get("document_id") if isinstance(metadata, dict) else None
            chunk_index_raw = metadata.get("chunk_index") if isinstance(metadata, dict) else None

            document_id: int | None = None
            try:
                if doc_id_raw is not None:
                    document_id = int(doc_id_raw)
            except (TypeError, ValueError):
                document_id = None

            chunk_index: int | None = None
            try:
                if chunk_index_raw is not None:
                    chunk_index = int(chunk_index_raw)
            except (TypeError, ValueError):
                chunk_index = None

            chunk_text = getattr(r, "chunk_text", "") or ""
            snippet = chunk_text.strip().replace("\n", " ")
            if len(snippet) > 240:
                snippet = snippet[:240].rstrip() + "…"

            rag_sources.append(
                RagSource(
                    document_id=document_id,
                    source=str(source) if source is not None else None,
                    chunk_index=chunk_index,
                    score=float(getattr(r, "score", 0.0)) if getattr(r, "score", None) is not None else None,
                    snippet=snippet if snippet else None,
                )
            )

    return MessageResponse(
        id=msg.id,  # type: ignore[attr-defined]
        session_id=msg.session_id,  # type: ignore[attr-defined]
        agent_id=msg.agent_id,  # type: ignore[attr-defined]
        conversation_id=msg.conversation_id,  # type: ignore[attr-defined]
        role=msg.role.value if hasattr(msg.role, "value") else msg.role,  # type: ignore[attr-defined]
        prompt=msg.prompt,  # type: ignore[attr-defined]
        content=msg.content,  # type: ignore[attr-defined]
        counter=msg.counter,  # type: ignore[attr-defined]
        created_at=msg.created_at,  # type: ignore[attr-defined]
        rag_used=rag_used,
        rag_sources=rag_sources,
    )
