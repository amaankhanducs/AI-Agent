"""Milvus vector store adapter — implements IVectorStore using pymilvus."""

from __future__ import annotations

import asyncio
from functools import partial

from pymilvus import (
    Collection,
    CollectionSchema,
    DataType,
    FieldSchema,
    connections,
    utility,
)

from ai_agent.domain.entities import VectorSearchResult
from ai_agent.domain.exceptions import ExternalServiceError
from ai_agent.domain.ports.vector_store import IVectorStore
from ai_agent.infrastructure.logging import get_logger

logger = get_logger(__name__)


class MilvusVectorStoreAdapter(IVectorStore):
    """Milvus 2.3+ vector store adapter.

    Handles collection management, vector insertion, and similarity search.
    Uses thread pool executor since pymilvus is synchronous.

    Args:
        host: Milvus server hostname.
        port: Milvus server port.
    """

    def __init__(self, host: str = "localhost", port: int = 19530) -> None:
        self._host = host
        self._port = port
        self._connected = False

    def _ensure_connection(self) -> None:
        """Establish connection to Milvus if not already connected."""
        if not self._connected:
            try:
                connections.connect(alias="default", host=self._host, port=str(self._port))
                self._connected = True
                logger.info("milvus_connected", host=self._host, port=self._port)
            except Exception as exc:
                logger.error("milvus_connection_error", error=str(exc))
                raise ExternalServiceError(
                    message=f"Failed to connect to Milvus at {self._host}:{self._port}: {exc}",
                ) from exc

    async def create_collection(
        self,
        collection_name: str,
        dimension: int,
    ) -> None:
        """Create a new Milvus collection with the specified vector dimension.

        Creates fields: id (primary key), text (VARCHAR), metadata_json (VARCHAR),
        and embedding (FLOAT_VECTOR). Automatically creates an IVF_FLAT index.

        Args:
            collection_name: Unique collection name.
            dimension: Vector dimensionality (e.g., 384).

        Raises:
            ExternalServiceError: If collection creation fails.
        """
        try:
            loop = asyncio.get_running_loop()
            await loop.run_in_executor(None, partial(self._create_collection_sync, collection_name, dimension))
            logger.info("milvus_collection_created", collection=collection_name, dimension=dimension)
        except ExternalServiceError:
            raise
        except Exception as exc:
            logger.error("milvus_create_error", collection=collection_name, error=str(exc))
            raise ExternalServiceError(
                message=f"Failed to create Milvus collection '{collection_name}': {exc}",
            ) from exc

    def _create_collection_sync(self, collection_name: str, dimension: int) -> None:
        """Synchronous collection creation logic."""
        self._ensure_connection()

        if utility.has_collection(collection_name):
            logger.info("milvus_collection_exists", collection=collection_name)
            return

        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
            FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=65535),
            FieldSchema(name="metadata_json", dtype=DataType.VARCHAR, max_length=65535),
            FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=dimension),
        ]
        schema = CollectionSchema(fields=fields, description=f"RAG collection: {collection_name}")
        collection = Collection(name=collection_name, schema=schema)

        # Create IVF_FLAT index for efficient similarity search
        index_params = {
            "metric_type": "IP",
            "index_type": "IVF_FLAT",
            "params": {"nlist": 128},
        }
        collection.create_index(field_name="embedding", index_params=index_params)

    async def insert(
        self,
        collection_name: str,
        vectors: list[list[float]],
        texts: list[str],
        metadata: list[dict[str, str | int | float]],
    ) -> list[int]:
        """Insert vectors with associated text chunks and metadata.

        Args:
            collection_name: Target collection.
            vectors: Embedding vectors.
            texts: Original text chunks.
            metadata: Metadata dictionaries (serialized to JSON strings).

        Returns:
            List of inserted primary key IDs.

        Raises:
            ExternalServiceError: If insertion fails.
        """
        try:
            import json

            loop = asyncio.get_running_loop()
            metadata_strs = [json.dumps(m) for m in metadata]

            def _insert_sync() -> list[int]:
                self._ensure_connection()
                collection = Collection(collection_name)
                result = collection.insert([texts, metadata_strs, vectors])
                collection.flush()
                return result.primary_keys

            ids = await loop.run_in_executor(None, _insert_sync)
            logger.info("milvus_insert", collection=collection_name, count=len(vectors))
            return ids

        except Exception as exc:
            logger.error("milvus_insert_error", collection=collection_name, error=str(exc))
            raise ExternalServiceError(
                message=f"Failed to insert vectors into Milvus: {exc}",
            ) from exc

    async def search(
        self,
        collection_name: str,
        query_vector: list[float],
        top_k: int = 5,
        score_threshold: float = 0.7,
    ) -> list[VectorSearchResult]:
        """Search for similar vectors using inner product similarity.

        Args:
            collection_name: Collection to search.
            query_vector: Query embedding vector.
            top_k: Maximum results to return.
            score_threshold: Minimum similarity score.

        Returns:
            Filtered and sorted VectorSearchResult list.

        Raises:
            ExternalServiceError: If search fails.
        """
        try:
            import json

            loop = asyncio.get_running_loop()

            def _search_sync() -> list[VectorSearchResult]:
                self._ensure_connection()
                collection = Collection(collection_name)
                collection.load()

                search_params = {"metric_type": "IP", "params": {"nprobe": 16}}
                results = collection.search(
                    data=[query_vector],
                    anns_field="embedding",
                    param=search_params,
                    limit=top_k,
                    output_fields=["text", "metadata_json"],
                )

                search_results: list[VectorSearchResult] = []
                for hits in results:
                    for hit in hits:
                        if hit.score >= score_threshold:
                            metadata_str = hit.entity.get("metadata_json", "{}")
                            metadata_dict = json.loads(metadata_str) if metadata_str else {}
                            search_results.append(
                                VectorSearchResult(
                                    chunk_text=hit.entity.get("text", ""),
                                    score=hit.score,
                                    metadata=metadata_dict,
                                )
                            )
                return search_results

            results = await loop.run_in_executor(None, _search_sync)
            logger.info("milvus_search", collection=collection_name, results=len(results))
            return results

        except Exception as exc:
            logger.error("milvus_search_error", collection=collection_name, error=str(exc))
            raise ExternalServiceError(
                message=f"Failed to search Milvus collection '{collection_name}': {exc}",
            ) from exc

    async def delete_collection(self, collection_name: str) -> None:
        """Delete an entire Milvus collection.

        Args:
            collection_name: Collection to delete.

        Raises:
            ExternalServiceError: If deletion fails.
        """
        try:
            loop = asyncio.get_running_loop()

            def _delete_sync() -> None:
                self._ensure_connection()
                if utility.has_collection(collection_name):
                    utility.drop_collection(collection_name)

            await loop.run_in_executor(None, _delete_sync)
            logger.info("milvus_collection_deleted", collection=collection_name)

        except Exception as exc:
            logger.error("milvus_delete_error", collection=collection_name, error=str(exc))
            raise ExternalServiceError(
                message=f"Failed to delete Milvus collection '{collection_name}': {exc}",
            ) from exc

    async def collection_exists(self, collection_name: str) -> bool:
        """Check if a collection exists in Milvus.

        Args:
            collection_name: Collection name to check.

        Returns:
            True if collection exists.
        """
        try:
            loop = asyncio.get_running_loop()

            def _check_sync() -> bool:
                self._ensure_connection()
                return utility.has_collection(collection_name)

            return await loop.run_in_executor(None, _check_sync)

        except Exception as exc:
            logger.error("milvus_exists_error", collection=collection_name, error=str(exc))
            raise ExternalServiceError(
                message=f"Failed to check Milvus collection '{collection_name}': {exc}",
            ) from exc
