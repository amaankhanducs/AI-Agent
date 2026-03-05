"""OpenAI embedding adapter — implements IEmbeddingService using OpenAI embeddings API."""

from __future__ import annotations

from openai import AsyncOpenAI, APIConnectionError, APIStatusError, RateLimitError as OpenAIRateLimitError

from ai_agent.domain.exceptions import ExternalServiceError, RateLimitError
from ai_agent.domain.ports.vector_store import IEmbeddingService
from ai_agent.infrastructure.logging import get_logger

logger = get_logger(__name__)

# Dimension lookup for supported OpenAI embedding models.
_MODEL_DIMENSIONS: dict[str, int] = {
    "text-embedding-3-small": 1536,
    "text-embedding-3-large": 3072,
    "text-embedding-ada-002": 1536,
}


class OpenAIEmbeddingAdapter(IEmbeddingService):
    """Embedding service using OpenAI's text-embedding API.

    Generates dense vector representations via the OpenAI embeddings
    endpoint. Uses ``text-embedding-3-small`` by default (1536-dim).

    Args:
        api_key: OpenAI API key.
        model: Embedding model identifier.
    """

    def __init__(
        self,
        api_key: str,
        model: str = "text-embedding-3-small",
    ) -> None:
        self._client = AsyncOpenAI(api_key=api_key)
        self._model = model
        self._dimension = _MODEL_DIMENSIONS.get(model, 1536)
        logger.info("openai_embedding_adapter_init", model=model, dimension=self._dimension)

    async def embed_text(self, text: str) -> list[float]:
        """Generate an embedding vector for a single text.

        Args:
            text: Text to embed.

        Returns:
            Embedding vector as a list of floats.

        Raises:
            RateLimitError: If OpenAI rate limits are hit.
            ExternalServiceError: For all other API failures.
        """
        try:
            response = await self._client.embeddings.create(
                input=text,
                model=self._model,
            )
            return response.data[0].embedding

        except OpenAIRateLimitError as exc:
            logger.warning("openai_embedding_rate_limit", error=str(exc))
            raise RateLimitError(
                message=f"OpenAI rate limit exceeded: {exc}",
            ) from exc

        except APIConnectionError as exc:
            logger.error("openai_embedding_connection_error", error=str(exc))
            raise ExternalServiceError(
                message=f"Failed to connect to OpenAI API: {exc}",
            ) from exc

        except APIStatusError as exc:
            logger.error("openai_embedding_api_error", status_code=exc.status_code, error=str(exc))
            raise ExternalServiceError(
                message=f"OpenAI API error (status {exc.status_code}): {exc.message}",
            ) from exc

        except Exception as exc:
            logger.error("openai_embedding_error", error=str(exc), text_length=len(text))
            raise ExternalServiceError(
                message=f"Failed to generate embedding: {exc}",
            ) from exc

    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for a batch of texts.

        The OpenAI API natively supports batch embedding in a single call.

        Args:
            texts: List of texts to embed.

        Returns:
            List of embedding vectors, one per input text.

        Raises:
            RateLimitError: If OpenAI rate limits are hit.
            ExternalServiceError: For all other API failures.
        """
        try:
            response = await self._client.embeddings.create(
                input=texts,
                model=self._model,
            )
            # Sort by index to guarantee order matches input order.
            sorted_data = sorted(response.data, key=lambda d: d.index)
            return [item.embedding for item in sorted_data]

        except OpenAIRateLimitError as exc:
            logger.warning("openai_batch_embedding_rate_limit", error=str(exc))
            raise RateLimitError(
                message=f"OpenAI rate limit exceeded: {exc}",
            ) from exc

        except APIConnectionError as exc:
            logger.error("openai_batch_embedding_connection_error", error=str(exc))
            raise ExternalServiceError(
                message=f"Failed to connect to OpenAI API: {exc}",
            ) from exc

        except APIStatusError as exc:
            logger.error(
                "openai_batch_embedding_api_error",
                status_code=exc.status_code,
                error=str(exc),
            )
            raise ExternalServiceError(
                message=f"OpenAI API error (status {exc.status_code}): {exc.message}",
            ) from exc

        except Exception as exc:
            logger.error("openai_batch_embedding_error", error=str(exc), batch_size=len(texts))
            raise ExternalServiceError(
                message=f"Failed to generate batch embeddings: {exc}",
            ) from exc

    def get_dimension(self) -> int:
        """Return the embedding vector dimensionality.

        Returns:
            1536 for text-embedding-3-small (default).
        """
        return self._dimension
