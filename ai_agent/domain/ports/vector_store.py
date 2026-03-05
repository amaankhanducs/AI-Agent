"""Vector store and embedding service ports — interfaces for RAG retrieval."""

from __future__ import annotations

from abc import ABC, abstractmethod

from ai_agent.domain.entities import VectorSearchResult


class IEmbeddingService(ABC):
    """Contract for text embedding generation.

    Implementations convert text into dense vector representations
    for similarity search in the vector store.
    """

    @abstractmethod
    async def embed_text(self, text: str) -> list[float]:
        """Generate an embedding vector for a single text string.

        Args:
            text: The text to embed.

        Returns:
            A list of floats representing the embedding vector.

        Raises:
            ExternalServiceError: If embedding generation fails.
        """
        ...

    @abstractmethod
    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Generate embedding vectors for a batch of texts.

        Args:
            texts: List of texts to embed.

        Returns:
            List of embedding vectors, one per input text.

        Raises:
            ExternalServiceError: If embedding generation fails.
        """
        ...

    @abstractmethod
    def get_dimension(self) -> int:
        """Return the dimensionality of the embedding vectors.

        Returns:
            Integer dimension (e.g., 384 for all-MiniLM-L6-v2).
        """
        ...


class IVectorStore(ABC):
    """Contract for vector database operations.

    Implementations handle collection management, insert, search, and delete
    operations against the underlying vector database (e.g., Milvus).
    """

    @abstractmethod
    async def create_collection(
        self,
        collection_name: str,
        dimension: int,
    ) -> None:
        """Create a new vector collection/index.

        Args:
            collection_name: Unique name for the collection.
            dimension: Dimensionality of vectors to store.

        Raises:
            ExternalServiceError: If collection creation fails.
        """
        ...

    @abstractmethod
    async def insert(
        self,
        collection_name: str,
        vectors: list[list[float]],
        texts: list[str],
        metadata: list[dict[str, str | int | float]],
    ) -> list[int]:
        """Insert vectors with associated texts and metadata.

        Args:
            collection_name: Target collection.
            vectors: Embedding vectors to insert.
            texts: Original text chunks corresponding to vectors.
            metadata: Metadata dictionaries for each vector.

        Returns:
            List of inserted IDs.

        Raises:
            ExternalServiceError: If insertion fails.
        """
        ...

    @abstractmethod
    async def search(
        self,
        collection_name: str,
        query_vector: list[float],
        top_k: int = 5,
        score_threshold: float = 0.7,
    ) -> list[VectorSearchResult]:
        """Search for similar vectors using a query vector.

        Args:
            collection_name: Collection to search.
            query_vector: The query embedding vector.
            top_k: Maximum number of results to return.
            score_threshold: Minimum similarity score to include.

        Returns:
            List of VectorSearchResult sorted by relevance.

        Raises:
            ExternalServiceError: If search fails.
        """
        ...

    @abstractmethod
    async def delete_collection(self, collection_name: str) -> None:
        """Delete an entire vector collection.

        Args:
            collection_name: Collection to delete.

        Raises:
            ExternalServiceError: If deletion fails.
        """
        ...

    @abstractmethod
    async def collection_exists(self, collection_name: str) -> bool:
        """Check if a collection exists.

        Args:
            collection_name: Collection name to check.

        Returns:
            True if collection exists, False otherwise.
        """
        ...
