"""Embedding adapter — implements IEmbeddingService using SentenceTransformers."""

from __future__ import annotations

import asyncio
from functools import partial

from sentence_transformers import SentenceTransformer

from ai_agent.domain.exceptions import ExternalServiceError
from ai_agent.domain.ports.vector_store import IEmbeddingService
from ai_agent.infrastructure.logging import get_logger

logger = get_logger(__name__)


class SentenceTransformerEmbeddingAdapter(IEmbeddingService):
    """Embedding service using SentenceTransformers all-MiniLM-L6-v2.

    Generates 384-dimensional dense vectors for text similarity search.
    Runs the model in a thread pool executor to avoid blocking the event loop.

    Args:
        model_name: SentenceTransformers model identifier.
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2") -> None:
        self._model_name = model_name
        self._model = SentenceTransformer(model_name)
        self._dimension = self._model.get_sentence_embedding_dimension()
        logger.info("embedding_model_loaded", model=model_name, dimension=self._dimension)

    async def embed_text(self, text: str) -> list[float]:
        """Generate an embedding vector for a single text.

        Runs encoding in a thread pool to avoid blocking async loop.

        Args:
            text: Text to embed.

        Returns:
            384-dimensional embedding vector.

        Raises:
            ExternalServiceError: If embedding generation fails.
        """
        try:
            loop = asyncio.get_running_loop()
            embedding = await loop.run_in_executor(
                None,
                partial(
                    self._model.encode,
                    text,
                    convert_to_numpy=True,
                    normalize_embeddings=True,
                ),
            )
            return embedding.tolist()
        except Exception as exc:
            logger.error("embedding_error", error=str(exc), text_length=len(text))
            raise ExternalServiceError(
                message=f"Failed to generate embedding: {exc}",
            ) from exc

    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for a batch of texts.

        Args:
            texts: List of texts to embed.

        Returns:
            List of 384-dimensional embedding vectors.

        Raises:
            ExternalServiceError: If batch embedding fails.
        """
        try:
            loop = asyncio.get_running_loop()
            embeddings = await loop.run_in_executor(
                None,
                partial(
                    self._model.encode,
                    texts,
                    convert_to_numpy=True,
                    batch_size=32,
                    normalize_embeddings=True,
                ),
            )
            return [e.tolist() for e in embeddings]
        except Exception as exc:
            logger.error("batch_embedding_error", error=str(exc), batch_size=len(texts))
            raise ExternalServiceError(
                message=f"Failed to generate batch embeddings: {exc}",
            ) from exc

    def get_dimension(self) -> int:
        """Return the embedding vector dimensionality.

        Returns:
            384 for all-MiniLM-L6-v2.
        """
        return int(self._dimension)
