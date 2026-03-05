"""Document routes — file upload, listing, download, and deletion endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile

from ai_agent.api.deps import get_current_user, get_document_service
from ai_agent.api.schemas.document_schemas import (
    DocumentListResponse,
    DocumentResponse,
    DownloadURLResponse,
)
from ai_agent.application.document_service import DocumentService
from ai_agent.domain.entities import DocumentEntity, UserEntity

router = APIRouter(tags=["documents"])


@router.post("/document/upload", response_model=DocumentResponse, status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    agent_id: str = Form(...),
    description: str = Form(default=""),
    current_user: UserEntity = Depends(get_current_user),
    service: DocumentService = Depends(get_document_service),
) -> DocumentResponse:
    """Upload a document and auto-vectorize for RAG.

    Accepts PDF, TXT, DOC, DOCX files up to 16MB.
    """
    file_content = await file.read()
    document = await service.upload_and_vectorize(
        user_id=current_user.id,  # type: ignore[arg-type]
        agent_id=agent_id,
        file_name=file.filename or "unknown",
        file_content=file_content,
        description=description,
    )
    return _to_doc_response(document)


@router.get("/documents", response_model=DocumentListResponse)
async def list_documents(
    agent_id: str | None = Query(default=None),
    current_user: UserEntity = Depends(get_current_user),
    service: DocumentService = Depends(get_document_service),
) -> DocumentListResponse:
    """List documents for the authenticated user, optionally filtered by agent."""
    documents = await service.list_documents(current_user.id, agent_id)  # type: ignore[arg-type]
    return DocumentListResponse(documents=[_to_doc_response(d) for d in documents])

@router.get("/document/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: int,
    current_user: UserEntity = Depends(get_current_user),
    service: DocumentService = Depends(get_document_service),
) -> DocumentResponse:
    """Get a single document for the authenticated user."""
    document = await service.get_document(current_user.id, document_id)  # type: ignore[arg-type]
    return _to_doc_response(document)


@router.get("/document/download", response_model=DownloadURLResponse)
async def generate_download_url(
    document_id: int = Query(...),
    expiry_seconds: int = Query(default=3600, ge=60, le=86400),
    current_user: UserEntity = Depends(get_current_user),
    service: DocumentService = Depends(get_document_service),
) -> DownloadURLResponse:
    """Generate a presigned download URL for a document."""
    url = await service.generate_download_url(
        user_id=current_user.id,  # type: ignore[arg-type]
        document_id=document_id,
        expiry_seconds=expiry_seconds,
    )
    return DownloadURLResponse(url=url, expires_in=expiry_seconds)


@router.delete("/document/{document_id}", status_code=204)
async def delete_document(
    document_id: int,
    current_user: UserEntity = Depends(get_current_user),
    service: DocumentService = Depends(get_document_service),
) -> None:
    """Soft-delete a document."""
    await service.soft_delete(
        user_id=current_user.id,  # type: ignore[arg-type]
        document_id=document_id,
    )


def _to_doc_response(d: DocumentEntity) -> DocumentResponse:
    vec_status = getattr(d, "vectorization_status", None) or getattr(
        d, "_vectorization_status", "not_applicable"
    )
    return DocumentResponse(
        id=d.id,
        user_id=d.user_id,
        agent_id=d.agent_id,
        file_name=d.file_name,
        description=d.description,
        file_path=d.file_path,
        file_size=d.file_size,
        mime_type=d.mime_type,
        vectorization_status=vec_status,
        created_at=d.created_at,
        updated_at=d.updated_at,
    )
