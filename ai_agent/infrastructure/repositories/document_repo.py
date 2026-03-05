"""SQLModel implementation of the document repository port."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import func, select

from ai_agent.domain.entities import DocumentEntity
from ai_agent.domain.ports.repositories import IDocumentRepository
from ai_agent.infrastructure.models import Document


class SQLDocumentRepository(IDocumentRepository):
    """PostgreSQL-backed document repository using SQLModel.

    Args:
        session: Active async database session.
    """

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, document: DocumentEntity) -> DocumentEntity:
        """Store document metadata.

        Args:
            document: Document entity to persist.

        Returns:
            Created document entity.
        """
        db_doc = Document(
            user_id=document.user_id,
            agent_id=document.agent_id,
            file_name=document.file_name,
            description=document.description,
            file_path=document.file_path,
            file_size=document.file_size,
            mime_type=document.mime_type,
            vectorization_status=document.vectorization_status or "not_applicable",
        )
        self._session.add(db_doc)
        await self._session.flush()
        await self._session.refresh(db_doc)
        return self._to_entity(db_doc)

    async def get_by_id(self, document_id: int) -> DocumentEntity | None:
        """Retrieve a document by ID.

        Args:
            document_id: Document database ID.

        Returns:
            Document entity if found.
        """
        result = await self._session.get(Document, document_id)
        if result and result.deleted_at is None:
            return self._to_entity(result)
        return None

    async def list_by_user(
        self,
        user_id: int,
        agent_id: str | None = None,
    ) -> list[DocumentEntity]:
        """List non-deleted documents for a user.

        Args:
            user_id: User's database ID.
            agent_id: Optional agent filter.

        Returns:
            List of document entities.
        """
        stmt = select(Document).where(
            Document.user_id == user_id,
            Document.deleted_at.is_(None),
        )
        if agent_id:
            stmt = stmt.where(Document.agent_id == agent_id)
        stmt = stmt.order_by(Document.created_at.desc())
        result = await self._session.execute(stmt)
        return [self._to_entity(row) for row in result.scalars().all()]

    async def soft_delete(self, document_id: int) -> None:
        """Soft-delete a document by setting deleted_at.

        Args:
            document_id: Document database ID.
        """
        db_doc = await self._session.get(Document, document_id)
        if db_doc:
            db_doc.deleted_at = datetime.now(timezone.utc).replace(tzinfo=None)
            self._session.add(db_doc)
            await self._session.flush()

    async def update_vectorization_status(self, document_id: int, status: str) -> None:
        db_doc = await self._session.get(Document, document_id)
        if db_doc and db_doc.deleted_at is None:
            db_doc.vectorization_status = status
            db_doc.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)
            self._session.add(db_doc)
            await self._session.flush()

    async def count_by_user(self, user_id: int) -> int:
        """Count non-deleted documents for a user.

        Args:
            user_id: User's database ID.

        Returns:
            Document count.
        """
        stmt = select(func.count()).where(
            Document.user_id == user_id,
            Document.deleted_at.is_(None),
        )
        result = await self._session.execute(stmt)
        return result.scalar_one()

    @staticmethod
    def _to_entity(db_doc: Document) -> DocumentEntity:
        """Convert ORM model to domain entity."""
        return DocumentEntity(
            id=db_doc.id,
            user_id=db_doc.user_id,
            agent_id=db_doc.agent_id,
            file_name=db_doc.file_name,
            description=db_doc.description,
            file_path=db_doc.file_path,
            file_size=db_doc.file_size,
            mime_type=db_doc.mime_type,
            vectorization_status=getattr(db_doc, "vectorization_status", "not_applicable"),
            created_at=db_doc.created_at,
            updated_at=db_doc.updated_at,
            deleted_at=db_doc.deleted_at,
        )
