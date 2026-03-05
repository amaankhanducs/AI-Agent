"""Domain enumerations — all enum types used across the application."""

from enum import Enum


class SessionStatus(str, Enum):
    """Status of a user chat session."""

    ACTIVE = "active"
    ARCHIVED = "archived"
    DELETED = "deleted"


class ConversationRole(str, Enum):
    """Role of a participant in a conversation."""

    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class FeedbackType(str, Enum):
    """Type of feedback on a message."""

    POSITIVE = "positive"
    NEGATIVE = "negative"


class LLMProvider(str, Enum):
    """Supported LLM providers."""

    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    MISTRAL = "mistral"


class LLMModel(str, Enum):
    """Supported LLM models organized by provider."""

    # OpenAI models
    GPT_4O = "gpt-4o"
    GPT_4O_MINI = "gpt-4o-mini"
    GPT_4_TURBO = "gpt-4-turbo"
    GPT_35_TURBO = "gpt-3.5-turbo"

    # Anthropic models
    CLAUDE_3_5_SONNET = "claude-3-5-sonnet-20241022"
    CLAUDE_3_OPUS = "claude-3-opus-20240229"

    # Google models
    GEMINI_2_FLASH = "gemini-2.0-flash"
    GEMINI_15_PRO = "gemini-1.5-pro"

    # Mistral models
    MISTRAL_LARGE = "mistral-large-latest"
    MISTRAL_MEDIUM = "mistral-medium-latest"


class VectorDBType(str, Enum):
    """Supported vector database types."""

    MILVUS = "milvus"


# Mapping of providers to their supported models
PROVIDER_MODELS: dict[LLMProvider, list[LLMModel]] = {
    LLMProvider.OPENAI: [
        LLMModel.GPT_4O,
        LLMModel.GPT_4O_MINI,
        LLMModel.GPT_4_TURBO,
        LLMModel.GPT_35_TURBO,
    ],
    LLMProvider.ANTHROPIC: [
        LLMModel.CLAUDE_3_5_SONNET,
        LLMModel.CLAUDE_3_OPUS,
    ],
    LLMProvider.GOOGLE: [
        LLMModel.GEMINI_2_FLASH,
        LLMModel.GEMINI_15_PRO,
    ],
    LLMProvider.MISTRAL: [
        LLMModel.MISTRAL_LARGE,
        LLMModel.MISTRAL_MEDIUM,
    ],
}
