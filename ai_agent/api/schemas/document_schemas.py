"""Document API schemas — request/response DTOs for document endpoints."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class DocumentResponse(BaseModel):
    """Document data in API responses."""

    id: int | None = None
    user_id: int
    agent_id: str
    file_name: str
    description: str
    file_path: str
    file_size: int
    mime_type: str
    vectorization_status: str = "not_applicable"
    created_at: datetime | None = None
    updated_at: datetime | None = None


class DocumentListResponse(BaseModel):
    """Response with list of documents."""

    documents: list[DocumentResponse]


class DownloadURLResponse(BaseModel):
    """Response with presigned download URL."""

    url: str
    expires_in: int
