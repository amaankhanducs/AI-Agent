"""Local file storage adapter — fallback when S3 is not configured.

Stores files on the local filesystem instead of S3. Useful for
development and testing without AWS credentials.
"""

from __future__ import annotations

import os
from pathlib import Path

from ai_agent.domain.exceptions import ExternalServiceError
from ai_agent.domain.ports.object_storage import IObjectStorage
from ai_agent.infrastructure.logging import get_logger

logger = get_logger(__name__)


class LocalStorageAdapter(IObjectStorage):
    """Local filesystem storage adapter.

    Stores uploaded files in a local directory structure,
    mimicking S3 key-based paths. No AWS credentials needed.

    Args:
        base_dir: Root directory for file storage.
    """

    def __init__(self, base_dir: str = "./storage") -> None:
        self._base_dir = Path(base_dir)
        self._base_dir.mkdir(parents=True, exist_ok=True)
        logger.info("local_storage_initialized", base_dir=str(self._base_dir.resolve()))

    async def upload(
        self,
        file_content: bytes,
        file_path: str,
        content_type: str,
    ) -> str:
        """Save a file to the local filesystem.

        Args:
            file_content: Raw file bytes.
            file_path: Relative path/key for the file.
            content_type: MIME type (stored as metadata, not enforced).

        Returns:
            The file path where the file was stored.

        Raises:
            ExternalServiceError: If write fails.
        """
        try:
            full_path = self._base_dir / file_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            full_path.write_bytes(file_content)
            logger.info("local_upload", path=file_path, size=len(file_content))
            return file_path
        except Exception as exc:
            logger.error("local_upload_error", path=file_path, error=str(exc))
            raise ExternalServiceError(
                message=f"Failed to save file locally: {exc}",
            ) from exc

    async def delete(self, file_path: str) -> None:
        """Delete a file from local storage.

        Args:
            file_path: Relative path/key of the file.

        Raises:
            ExternalServiceError: If deletion fails.
        """
        try:
            full_path = self._base_dir / file_path
            if full_path.exists():
                full_path.unlink()
            logger.info("local_delete", path=file_path)
        except Exception as exc:
            logger.error("local_delete_error", path=file_path, error=str(exc))
            raise ExternalServiceError(
                message=f"Failed to delete local file: {exc}",
            ) from exc

    async def generate_presigned_url(
        self,
        file_path: str,
        expiry_seconds: int = 3600,
    ) -> str:
        """Return the local file path as a 'URL'.

        In local mode, this just returns the absolute path.

        Args:
            file_path: Relative path/key of the file.
            expiry_seconds: Ignored in local mode.

        Returns:
            Absolute file path string.
        """
        full_path = self._base_dir / file_path
        return f"file://{full_path.resolve()}"
