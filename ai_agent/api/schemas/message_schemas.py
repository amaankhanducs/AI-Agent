"""Message API schemas — request/response DTOs for message/chat endpoints."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class SendMessageRequest(BaseModel):
    """Request body for sending a chat message."""

    session_id: str = Field(..., min_length=1)
    conversation_id: str = Field(..., min_length=1)
    message: str = Field(..., min_length=1, max_length=32000)

class RagSource(BaseModel):
    """One retrieved chunk used as RAG context."""

    document_id: int | None = None
    source: str | None = None
    chunk_index: int | None = None
    score: float | None = None
    snippet: str | None = None


class MessageResponse(BaseModel):
    """Message data in API responses."""

    id: int | None = None
    session_id: int
    agent_id: str | None = None
    conversation_id: str
    role: str
    prompt: str | None = None
    content: str
    counter: int
    created_at: datetime | None = None
    rag_used: bool = False
    rag_sources: list[RagSource] = []


class ConversationResponse(BaseModel):
    """Paginated conversation response."""

    messages: list[MessageResponse]
    next_cursor: str | None = None


class SubmitFeedbackRequest(BaseModel):
    """Request body for submitting message feedback.

    user_id is derived from the authenticated user's JWT token.
    """

    message_id: int
    is_positive: bool


class FeedbackResponse(BaseModel):
    """Feedback data in API responses."""

    id: int | None = None
    user_id: int
    message_id: int
    is_positive: bool
    created_at: datetime | None = None
