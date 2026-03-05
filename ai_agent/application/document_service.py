"""Document service — handles file upload, vectorization, and management."""

from __future__ import annotations

import io
import os
import tempfile
import uuid

from ai_agent.domain.entities import DocumentEntity
from ai_agent.domain.exceptions import NotFoundError, ValidationError
from ai_agent.domain.ports.object_storage import IObjectStorage
from ai_agent.domain.ports.repositories import IAgentRepository, IDocumentRepository
from ai_agent.domain.ports.vector_store import IEmbeddingService, IVectorStore
from ai_agent.infrastructure.logging import get_logger

logger = get_logger(__name__)

ALLOWED_EXTENSIONS = frozenset({"txt", "pdf", "doc", "docx"})
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16 MB

MIME_TYPE_MAP: dict[str, str] = {
    "txt": "text/plain",
    "pdf": "application/pdf",
    "doc": "application/msword",
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}


class DocumentService:
    """Application service for document management and vectorization.

    Handles file validation, S3 upload, text extraction, chunking,
    embedding, and vector store insertion for RAG.

    Args:
        document_repo: Document metadata persistence port.
        agent_repo: Agent data persistence port.
        object_storage: File storage port (S3).
        vector_store: Vector database port.
        embedding_service: Text embedding port.
    """

    def __init__(
        self,
        document_repo: IDocumentRepository,
        agent_repo: IAgentRepository,
        object_storage: IObjectStorage,
        vector_store: IVectorStore,
        embedding_service: IEmbeddingService,
    ) -> None:
        self._document_repo = document_repo
        self._agent_repo = agent_repo
        self._object_storage = object_storage
        self._vector_store = vector_store
        self._embedding_service = embedding_service

    async def upload_and_vectorize(
        self,
        user_id: int,
        agent_id: str,
        file_name: str,
        file_content: bytes,
        description: str = "",
        chunk_size: int = 512,
        chunk_overlap: int = 50,
    ) -> DocumentEntity:
        """Upload a document to S3 and vectorize it for RAG.

        Performs: validation → S3 upload → text extraction → chunking →
        embedding → Milvus insertion → metadata persistence.

        Args:
            user_id: Owner's user ID.
            agent_id: Associated agent ID.
            file_name: Original filename.
            file_content: Raw file bytes.
            description: Optional file description.
            chunk_size: Characters per text chunk.
            chunk_overlap: Overlap between chunks.

        Returns:
            Created document entity.

        Raises:
            ValidationError: If file type or size is invalid.
            NotFoundError: If agent not found.
        """
        # Validate file
        ext = self._get_extension(file_name)
        if ext not in ALLOWED_EXTENSIONS:
            raise ValidationError(
                message=f"File type '.{ext}' not allowed. Allowed: {', '.join(ALLOWED_EXTENSIONS)}",
                code="INVALID_FILE_TYPE",
            )

        if len(file_content) > MAX_FILE_SIZE:
            raise ValidationError(
                message=f"File size {len(file_content)} bytes exceeds limit of {MAX_FILE_SIZE} bytes",
                code="FILE_TOO_LARGE",
            )

        # Verify agent exists
        agent = await self._agent_repo.get_by_id(agent_id)
        if not agent or agent.deleted:
            raise NotFoundError(
                message=f"Agent '{agent_id}' not found",
                code="AGENT_NOT_FOUND",
            )

        # Upload to S3
        s3_key = f"documents/{user_id}/{agent_id}/{uuid.uuid4()}/{file_name}"
        mime_type = MIME_TYPE_MAP.get(ext, "application/octet-stream")
        await self._object_storage.upload(file_content, s3_key, mime_type)

        # Store document metadata
        document = DocumentEntity(
            user_id=user_id,
            agent_id=agent_id,
            file_name=file_name,
            description=description,
            file_path=s3_key,
            file_size=len(file_content),
            mime_type=mime_type,
            vectorization_status="processing" if agent.vector_store_name else "not_applicable",
        )
        created_doc = await self._document_repo.create(document)

        # Extract text and vectorize if agent has a data store
        vectorization_status = "not_applicable"
        if agent.vector_store_name:
            try:
                text = await self._extract_text(file_content, file_name, ext)
                chunks = self._chunk_text(text, chunk_size, chunk_overlap)

                if chunks:
                    embeddings = await self._embedding_service.embed_batch(chunks)
                    metadata = [
                        {
                            "source": file_name,
                            "document_id": str(created_doc.id),
                            "chunk_index": idx,
                        }
                        for idx in range(len(chunks))
                    ]
                    await self._vector_store.insert(
                        collection_name=agent.vector_store_name,
                        vectors=embeddings,
                        texts=chunks,
                        metadata=metadata,
                    )
                    logger.info(
                        "document_vectorized",
                        document_id=created_doc.id,
                        chunks=len(chunks),
                        collection=agent.vector_store_name,
                    )
                    vectorization_status = "success"
                else:
                    vectorization_status = "empty_content"
            except Exception as exc:
                logger.error("vectorization_error", document_id=created_doc.id, error=str(exc))
                vectorization_status = "failed"

        logger.info("document_uploaded", document_id=created_doc.id, file_name=file_name)
        if created_doc.id is not None:
            await self._document_repo.update_vectorization_status(created_doc.id, vectorization_status)
        created_doc.vectorization_status = vectorization_status
        return created_doc

    async def list_documents(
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
        return await self._document_repo.list_by_user(user_id, agent_id)

    async def get_document(self, user_id: int, document_id: int) -> DocumentEntity:
        """Get one document for the authenticated user."""
        document = await self._document_repo.get_by_id(document_id)
        if not document:
            raise NotFoundError(
                message=f"Document {document_id} not found",
                code="DOCUMENT_NOT_FOUND",
            )
        if document.user_id != user_id:
            raise AuthorizationError(
                message="You do not have permission to access this document",
                code="DOCUMENT_ACCESS_DENIED",
            )
        return document

    async def generate_download_url(
        self,
        user_id: int,
        document_id: int,
        expiry_seconds: int = 3600,
    ) -> str:
        """Generate a presigned download URL for a document.

        Args:
            document_id: Document database ID.
            expiry_seconds: URL validity duration.

        Returns:
            Presigned URL string.

        Raises:
            NotFoundError: If document not found.
        """
        document = await self.get_document(user_id=user_id, document_id=document_id)
        return await self._object_storage.generate_presigned_url(document.file_path, expiry_seconds)

    async def soft_delete(self, user_id: int, document_id: int) -> None:
        """Soft-delete a document.

        Args:
            document_id: Document database ID.

        Raises:
            NotFoundError: If document not found.
        """
        await self.get_document(user_id=user_id, document_id=document_id)
        await self._document_repo.soft_delete(document_id)
        logger.info("document_deleted", document_id=document_id)

    async def _extract_text(self, file_content: bytes, file_name: str, ext: str) -> str:
        """Extract text from a document using LangChain loaders.

        Args:
            file_content: Raw file bytes.
            file_name: Original filename.
            ext: File extension.

        Returns:
            Extracted text string.
        """
        import asyncio
        from functools import partial

        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(
            None,
            partial(self._extract_text_sync, file_content, file_name, ext),
        )

    @staticmethod
    def _extract_text_sync(file_content: bytes, file_name: str, ext: str) -> str:
        """Synchronous text extraction using LangChain document loaders."""
        with tempfile.NamedTemporaryFile(suffix=f".{ext}", delete=False) as tmp:
            tmp.write(file_content)
            tmp_path = tmp.name

        try:
            if ext == "pdf":
                from langchain_community.document_loaders import PyPDFLoader
                loader = PyPDFLoader(tmp_path)
            elif ext == "txt":
                from langchain_community.document_loaders import TextLoader
                loader = TextLoader(tmp_path, encoding="utf-8")
            elif ext in ("doc", "docx"):
                from langchain_community.document_loaders import Docx2txtLoader
                loader = Docx2txtLoader(tmp_path)
            else:
                return ""

            documents = loader.load()
            return "\n\n".join(doc.page_content for doc in documents)
        finally:
            os.unlink(tmp_path)

    @staticmethod
    def _chunk_text(text: str, chunk_size: int, chunk_overlap: int) -> list[str]:
        """Split text into overlapping chunks using LangChain splitter.

        Args:
            text: Full document text.
            chunk_size: Target characters per chunk.
            chunk_overlap: Overlap between consecutive chunks.

        Returns:
            List of text chunk strings.
        """
        from langchain_text_splitters import RecursiveCharacterTextSplitter

        if not text.strip():
            return []

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""],
        )
        return splitter.split_text(text)

    @staticmethod
    def _get_extension(file_name: str) -> str:
        """Extract lowercase file extension from filename."""
        return file_name.rsplit(".", maxsplit=1)[-1].lower() if "." in file_name else ""
