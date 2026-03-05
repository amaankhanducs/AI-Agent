"""Prompt builder — assembles message lists for LLM API calls.

Responsible for constructing the ordered list of messages (system, context,
history, user) that gets sent to the LLM provider.
"""

from __future__ import annotations

from ai_agent.domain.entities import AgentSettingsEntity, MessageEntity, VectorSearchResult
from ai_agent.domain.enums import ConversationRole
from ai_agent.domain.ports.llm_provider import LLMMessage

DEFAULT_SYSTEM_PROMPT = (
    "You are a helpful AI assistant. Answer questions accurately and concisely. "
    "If you are provided with context from documents, use it to inform your answers. "
    "If you don't know the answer, say so — do not make things up."
)

RAG_SYSTEM_ADDENDUM = (
    "\n\nIMPORTANT: You have access to the user's uploaded documents. "
    "When document context is provided, you MUST base your answer primarily on that context. "
    "Always provide detailed, comprehensive answers using the document content. "
    "If the context partially answers the question, use what is available and note what is missing. "
    "Only say you cannot find information if the provided context is completely irrelevant."
)

RAG_CONTEXT_TEMPLATE = (
    "The following context has been retrieved from the user's uploaded documents. "
    "You MUST use this information as the primary source for your answer. "
    "Provide a detailed response based on this context:\n\n"
    "---\n{context}\n---\n\n"
    "User's question: {question}"
)


class PromptBuilder:
    """Assembles the message list for LLM API calls.

    Combines system prompt, conversation history, RAG context, and
    the current user message into the correct format for the LLM.
    """

    def build_messages(
        self,
        user_message: str,
        agent_settings: AgentSettingsEntity,
        conversation_history: list[MessageEntity] | None = None,
        search_results: list[VectorSearchResult] | None = None,
    ) -> list[LLMMessage]:
        """Build the ordered message list for an LLM completion request.

        Args:
            user_message: The user's current message.
            agent_settings: Settings containing system prompt and memory config.
            conversation_history: Previous messages if memory is preserved.
            search_results: RAG search results to include as context.

        Returns:
            Ordered list of LLMMessage objects ready for the provider.
        """
        messages: list[LLMMessage] = []

        # 1. System prompt (enhanced when RAG context is available)
        system_prompt = agent_settings.llm_system_prompt or DEFAULT_SYSTEM_PROMPT
        if search_results:
            system_prompt += RAG_SYSTEM_ADDENDUM
        messages.append(LLMMessage(role="system", content=system_prompt))

        # 2. Conversation history (if preserve_memory is enabled)
        if agent_settings.preserve_memory and conversation_history:
            for msg in conversation_history:
                messages.append(
                    LLMMessage(
                        role=msg.role.value if isinstance(msg.role, ConversationRole) else msg.role,
                        content=msg.content,
                    )
                )

        # 3. User message with RAG context
        if search_results:
            context_text = self._format_context(search_results)
            augmented_message = RAG_CONTEXT_TEMPLATE.format(
                context=context_text,
                question=user_message,
            )
            messages.append(LLMMessage(role="user", content=augmented_message))
        else:
            messages.append(LLMMessage(role="user", content=user_message))

        return messages

    def _format_context(self, search_results: list[VectorSearchResult]) -> str:
        """Format vector search results into a context string.

        Each chunk is numbered and includes its similarity score for
        transparency. Chunks are separated by blank lines.

        Args:
            search_results: List of vector search results.

        Returns:
            Formatted context string.
        """
        chunks: list[str] = []
        for idx, result in enumerate(search_results, start=1):
            source = result.metadata.get("source", "unknown")
            chunks.append(
                f"[Chunk {idx}] (source: {source}, relevance: {result.score:.2f})\n"
                f"{result.chunk_text}"
            )
        return "\n\n".join(chunks)
