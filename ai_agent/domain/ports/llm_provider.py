"""LLM provider port — abstract interface for language model interactions."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class LLMMessage:
    """A single message in an LLM conversation.

    Attributes:
        role: The role of the speaker (system, user, assistant).
        content: The text content of the message.
    """

    role: str = ""
    content: str = ""


@dataclass
class LLMResponse:
    """Response from an LLM provider.

    Attributes:
        content: The generated text response.
        model: The model that generated the response.
        usage: Token usage statistics.
        finish_reason: Why the model stopped generating.
    """

    content: str = ""
    model: str = ""
    usage: dict[str, int] = field(default_factory=dict)
    finish_reason: str = ""


class ILLMProvider(ABC):
    """Contract for language model inference providers.

    Implementations must handle provider-specific API calls,
    error handling, and response normalization.
    """

    @abstractmethod
    async def chat_completion(
        self,
        messages: list[LLMMessage],
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        json_mode: bool = False,
    ) -> LLMResponse:
        """Send a chat completion request to the LLM provider.

        Args:
            messages: Ordered list of conversation messages.
            model: The model identifier to use.
            temperature: Sampling temperature (0.0 to 2.0).
            max_tokens: Maximum tokens in the response.
            json_mode: Whether to request structured JSON output.

        Returns:
            LLMResponse with generated content and metadata.

        Raises:
            ExternalServiceError: If the provider API call fails.
            RateLimitError: If rate limits are exceeded.
        """
        ...
