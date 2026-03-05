"""Object storage port — abstract interface for file storage operations."""

from __future__ import annotations

from abc import ABC, abstractmethod


class IObjectStorage(ABC):
    """Contract for cloud object storage operations.

    Implementations handle file upload, deletion, and presigned URL
    generation for a cloud storage backend (e.g., AWS S3).
    """

    @abstractmethod
    async def upload(
        self,
        file_content: bytes,
        file_path: str,
        content_type: str,
    ) -> str:
        """Upload a file to object storage.

        Args:
            file_content: Raw bytes of the file to upload.
            file_path: The destination key/path in the storage bucket.
            content_type: MIME type of the file.

        Returns:
            The storage path/key where the file was saved.

        Raises:
            ExternalServiceError: If upload fails.
        """
        ...

    @abstractmethod
    async def delete(self, file_path: str) -> None:
        """Delete a file from object storage.

        Args:
            file_path: The key/path of the file to delete.

        Raises:
            ExternalServiceError: If deletion fails.
        """
        ...

    @abstractmethod
    async def generate_presigned_url(
        self,
        file_path: str,
        expiry_seconds: int = 3600,
    ) -> str:
        """Generate a time-limited download URL for a stored file.

        Args:
            file_path: The key/path of the file.
            expiry_seconds: How long the URL should remain valid.

        Returns:
            A presigned URL string.

        Raises:
            ExternalServiceError: If URL generation fails.
        """
        ...
