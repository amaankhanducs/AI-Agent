"""OpenAI LLM adapter — implements ILLMProvider using the OpenAI SDK."""

from __future__ import annotations

from openai import AsyncOpenAI, APIConnectionError, APIStatusError, RateLimitError as OpenAIRateLimitError

from ai_agent.domain.exceptions import ExternalServiceError, RateLimitError
from ai_agent.domain.ports.llm_provider import ILLMProvider, LLMMessage, LLMResponse
from ai_agent.infrastructure.logging import get_logger

logger = get_logger(__name__)


class OpenAIAdapter(ILLMProvider):
    """OpenAI GPT adapter implementing the LLM provider port.

    Uses the official OpenAI async client for non-blocking API calls.

    Args:
        api_key: OpenAI API key.
    """

    def __init__(self, api_key: str) -> None:
        self._client = AsyncOpenAI(api_key=api_key)

    async def chat_completion(
        self,
        messages: list[LLMMessage],
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        json_mode: bool = False,
    ) -> LLMResponse:
        """Send a chat completion request to OpenAI.

        Args:
            messages: Ordered conversation messages.
            model: OpenAI model identifier (e.g., gpt-4o).
            temperature: Sampling temperature.
            max_tokens: Maximum response tokens.
            json_mode: Whether to request JSON output.

        Returns:
            LLMResponse with generated content and metadata.

        Raises:
            RateLimitError: If OpenAI rate limits are hit.
            ExternalServiceError: For all other API failures.
        """
        try:
            openai_messages = [
                {"role": msg.role, "content": msg.content} for msg in messages
            ]

            kwargs: dict = {
                "model": model,
                "messages": openai_messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            }

            if json_mode:
                kwargs["response_format"] = {"type": "json_object"}

            logger.info(
                "openai_request",
                model=model,
                message_count=len(messages),
                temperature=temperature,
                max_tokens=max_tokens,
            )

            response = await self._client.chat.completions.create(**kwargs)

            choice = response.choices[0]
            usage = {}
            if response.usage:
                usage = {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens,
                }

            logger.info(
                "openai_response",
                model=response.model,
                finish_reason=choice.finish_reason,
                usage=usage,
            )

            return LLMResponse(
                content=choice.message.content or "",
                model=response.model,
                usage=usage,
                finish_reason=choice.finish_reason or "",
            )

        except OpenAIRateLimitError as exc:
            logger.warning("openai_rate_limit", error=str(exc))
            raise RateLimitError(
                message=f"OpenAI rate limit exceeded: {exc}",
            ) from exc

        except APIConnectionError as exc:
            logger.error("openai_connection_error", error=str(exc))
            raise ExternalServiceError(
                message=f"Failed to connect to OpenAI API: {exc}",
            ) from exc

        except APIStatusError as exc:
            logger.error("openai_api_error", status_code=exc.status_code, error=str(exc))
            raise ExternalServiceError(
                message=f"OpenAI API error (status {exc.status_code}): {exc.message}",
            ) from exc

        except Exception as exc:
            logger.error("openai_unexpected_error", error=str(exc), error_type=type(exc).__name__)
            raise ExternalServiceError(
                message=f"Unexpected error during OpenAI API call: {exc}",
            ) from exc
