"""S3 object storage adapter — implements IObjectStorage using boto3."""

from __future__ import annotations

import asyncio
from functools import partial

import boto3
from botocore.exceptions import ClientError

from ai_agent.domain.exceptions import ExternalServiceError
from ai_agent.domain.ports.object_storage import IObjectStorage
from ai_agent.infrastructure.logging import get_logger

logger = get_logger(__name__)


class S3ObjectStorageAdapter(IObjectStorage):
    """AWS S3 object storage adapter.

    Uses boto3 synchronous client wrapped with thread pool executor
    for non-blocking async operation.

    Args:
        access_key: AWS access key ID.
        secret_key: AWS secret access key.
        bucket_name: Default S3 bucket name.
        region: AWS region.
    """

    def __init__(
        self,
        access_key: str,
        secret_key: str,
        bucket_name: str,
        region: str = "ap-south-1",
    ) -> None:
        self._bucket_name = bucket_name
        self._client = boto3.client(
            "s3",
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            region_name=region,
        )

    async def upload(
        self,
        file_content: bytes,
        file_path: str,
        content_type: str,
    ) -> str:
        """Upload a file to S3.

        Args:
            file_content: Raw file bytes.
            file_path: Destination key in the bucket.
            content_type: MIME type of the file.

        Returns:
            The S3 key where the file was stored.

        Raises:
            ExternalServiceError: If upload fails.
        """
        try:
            loop = asyncio.get_running_loop()

            def _upload_sync() -> str:
                self._client.put_object(
                    Bucket=self._bucket_name,
                    Key=file_path,
                    Body=file_content,
                    ContentType=content_type,
                )
                return file_path

            result = await loop.run_in_executor(None, _upload_sync)
            logger.info("s3_upload", bucket=self._bucket_name, key=file_path, size=len(file_content))
            return result

        except ClientError as exc:
            logger.error("s3_upload_error", key=file_path, error=str(exc))
            raise ExternalServiceError(
                message=f"Failed to upload file to S3: {exc}",
            ) from exc

    async def delete(self, file_path: str) -> None:
        """Delete a file from S3.

        Args:
            file_path: The key of the file to delete.

        Raises:
            ExternalServiceError: If deletion fails.
        """
        try:
            loop = asyncio.get_running_loop()
            await loop.run_in_executor(
                None,
                partial(
                    self._client.delete_object,
                    Bucket=self._bucket_name,
                    Key=file_path,
                ),
            )
            logger.info("s3_delete", bucket=self._bucket_name, key=file_path)

        except ClientError as exc:
            logger.error("s3_delete_error", key=file_path, error=str(exc))
            raise ExternalServiceError(
                message=f"Failed to delete file from S3: {exc}",
            ) from exc

    async def generate_presigned_url(
        self,
        file_path: str,
        expiry_seconds: int = 3600,
    ) -> str:
        """Generate a time-limited download URL.

        Args:
            file_path: The key of the file.
            expiry_seconds: URL validity duration.

        Returns:
            Presigned URL string.

        Raises:
            ExternalServiceError: If URL generation fails.
        """
        try:
            loop = asyncio.get_running_loop()

            def _generate_sync() -> str:
                url: str = self._client.generate_presigned_url(
                    "get_object",
                    Params={"Bucket": self._bucket_name, "Key": file_path},
                    ExpiresIn=expiry_seconds,
                )
                return url

            url = await loop.run_in_executor(None, _generate_sync)
            logger.info("s3_presigned_url", key=file_path, expiry=expiry_seconds)
            return url

        except ClientError as exc:
            logger.error("s3_presigned_error", key=file_path, error=str(exc))
            raise ExternalServiceError(
                message=f"Failed to generate presigned URL: {exc}",
            ) from exc
