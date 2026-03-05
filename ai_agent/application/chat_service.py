"""Chat service — THE CORE: orchestrates the RAG pipeline and LLM interaction."""

from __future__ import annotations

from ai_agent.domain.entities import (
    FeedbackEntity,
    MessageEntity,
    VectorSearchResult,
)
from ai_agent.domain.enums import ConversationRole
from ai_agent.domain.exceptions import AuthorizationError, ConflictError, NotFoundError
from ai_agent.domain.ports.llm_provider import ILLMProvider
from ai_agent.domain.ports.repositories import IAgentRepository, IMessageRepository, ISessionRepository
from ai_agent.domain.ports.vector_store import IEmbeddingService, IVectorStore
from ai_agent.infrastructure.logging import get_logger
from ai_agent.infrastructure.prompt_builder import PromptBuilder

logger = get_logger(__name__)


class ChatService:
    """Application service for the core chat/RAG pipeline.

    This is the most important service in the system. It orchestrates:
    1. Session validation
    2. Conversation history loading
    3. RAG retrieval (embedding + vector search)
    4. Prompt assembly
    5. LLM completion
    6. Message persistence

    Args:
        session_repo: Session data persistence port.
        message_repo: Message data persistence port.
        agent_repo: Agent data persistence port.
        llm_provider: LLM inference port.
        vector_store: Vector database port.
        embedding_service: Text embedding port.
        prompt_builder: Prompt assembly utility.
    """

    def __init__(
        self,
        session_repo: ISessionRepository,
        message_repo: IMessageRepository,
        agent_repo: IAgentRepository,
        llm_provider: ILLMProvider,
        vector_store: IVectorStore,
        embedding_service: IEmbeddingService,
        prompt_builder: PromptBuilder,
    ) -> None:
        self._session_repo = session_repo
        self._message_repo = message_repo
        self._agent_repo = agent_repo
        self._llm_provider = llm_provider
        self._vector_store = vector_store
        self._embedding_service = embedding_service
        self._prompt_builder = prompt_builder

    async def send_message(
        self,
        session_id: str,
        conversation_id: str,
        user_message: str,
        user_id: int | None = None,
    ) -> MessageEntity:
        """Process a user message through the full RAG pipeline.

        This method executes the following steps in order:
        1. Validate session exists
        2. Load conversation history
        3. Set session title if first message
        4. Load agent settings
        5. RAG retrieval (if data store enabled):
           a. Generate REAL embedding of user's question
           b. Search vector store
           c. Format retrieved chunks
        6. Build prompt with system message, history, context, question
        7. Store user message in DB
        8. Call LLM provider (from agent settings, not hardcoded)
        9. Store assistant response in DB
        10. Return assistant response

        Args:
            session_id: Unique session identifier string.
            conversation_id: Conversation thread identifier.
            user_message: The user's question or message.

        Returns:
            The assistant's response as a MessageEntity.

        Raises:
            NotFoundError: If session, agent, or settings not found.
            ExternalServiceError: If LLM or vector store calls fail.
        """
        # Step 1: Validate session exists
        session = await self._session_repo.get_by_session_id(session_id)
        if not session:
            raise NotFoundError(
                message=f"Session '{session_id}' not found",
                code="SESSION_NOT_FOUND",
            )

        # Step 1b: Verify the authenticated user owns this session
        if user_id is not None and session.user_id != user_id:
            raise AuthorizationError(
                message="You do not have permission to send messages in this session",
                code="SESSION_ACCESS_DENIED",
            )

        # Step 2: Load conversation history
        history = await self._message_repo.get_conversation_history(conversation_id)

        # Step 3: Set title from first message if empty
        if not session.title:
            title = user_message[:50].strip()
            await self._session_repo.update_title(session_id, title)

        # Step 4: Load agent settings
        agent_settings = await self._agent_repo.get_settings(session.agent_id)
        if not agent_settings:
            raise NotFoundError(
                message=f"Settings for agent '{session.agent_id}' not found",
                code="SETTINGS_NOT_FOUND",
            )

        # Step 5: RAG retrieval (if agent has data store)
        search_results: list[VectorSearchResult] = []
        if agent_settings.has_data_store:
            agent = await self._agent_repo.get_by_id(session.agent_id)
            if agent and agent.vector_store_name:
                # Step 5a: Build a context-aware search query
                # For follow-up questions like "tell me functions in it",
                # we need to resolve pronouns using recent conversation history.
                search_query = self._build_search_query(user_message, history)

                # Step 5b: Generate embedding of the enriched search query
                query_embedding = await self._embedding_service.embed_text(search_query)

                # Step 5c: Search vector store with real embedding
                search_results = await self._vector_store.search(
                    collection_name=agent.vector_store_name,
                    query_vector=query_embedding,
                    top_k=agent_settings.vector_max_chunks,
                    score_threshold=agent_settings.vector_similarity_threshold,
                )

                logger.info(
                    "rag_retrieval",
                    session_id=session_id,
                    search_query=search_query,
                    chunks_found=len(search_results),
                    collection=agent.vector_store_name,
                )

        # Step 6: Build prompt
        messages = self._prompt_builder.build_messages(
            user_message=user_message,
            agent_settings=agent_settings,
            conversation_history=history if agent_settings.preserve_memory else None,
            search_results=search_results if search_results else None,
        )

        # Step 7: Store user message in DB
        next_counter = await self._message_repo.get_next_counter(conversation_id)
        user_msg = MessageEntity(
            session_id=session.id,  # type: ignore[arg-type]
            agent_id=session.agent_id,
            conversation_id=conversation_id,
            role=ConversationRole.USER,
            prompt=user_message,
            content=user_message,
            counter=next_counter,
        )
        await self._message_repo.create(user_msg)

        # Step 8: Call LLM provider (uses model from agent settings)
        model_name = (
            agent_settings.llm_model.value
            if hasattr(agent_settings.llm_model, "value")
            else str(agent_settings.llm_model)
        )
        llm_response = await self._llm_provider.chat_completion(
            messages=messages,
            model=model_name,
            temperature=agent_settings.llm_temperature,
            max_tokens=agent_settings.llm_max_tokens,
            json_mode=agent_settings.llm_json_prompt,
        )

        # Step 9: Store assistant response in DB
        assistant_msg = MessageEntity(
            session_id=session.id,  # type: ignore[arg-type]
            agent_id=session.agent_id,
            conversation_id=conversation_id,
            role=ConversationRole.ASSISTANT,
            content=llm_response.content,
            counter=next_counter + 1,
        )
        saved_response = await self._message_repo.create(assistant_msg)

        # Attach non-persisted RAG metadata for API/UI transparency.
        # This is intentionally not stored in DB to keep schema simple.
        saved_response._rag_used = bool(search_results)  # type: ignore[attr-defined]
        saved_response._rag_sources = search_results  # type: ignore[attr-defined]

        logger.info(
            "chat_message_processed",
            session_id=session_id,
            conversation_id=conversation_id,
            model=llm_response.model,
            usage=llm_response.usage,
        )

        # Step 10: Return response
        return saved_response

    async def get_conversation(
        self,
        conversation_id: str,
        cursor: str | None = None,
        limit: int = 50,
    ) -> tuple[list[MessageEntity], str | None]:
        """Get paginated conversation messages.

        Args:
            conversation_id: Conversation thread identifier.
            cursor: Base64-encoded pagination cursor.
            limit: Maximum messages per page.

        Returns:
            Tuple of (messages, next_cursor).
        """
        return await self._message_repo.list_by_conversation(
            conversation_id=conversation_id,
            cursor=cursor,
            limit=limit,
        )

    async def submit_feedback(
        self,
        user_id: int,
        message_id: int,
        is_positive: bool,
    ) -> FeedbackEntity:
        """Submit feedback (thumbs up/down) on a message.

        Args:
            user_id: User providing feedback.
            message_id: Message being rated.
            is_positive: True for thumbs up, False for thumbs down.

        Returns:
            Created feedback entity.

        Raises:
            NotFoundError: If message not found.
        """
        message = await self._message_repo.get_by_id(message_id)
        if not message:
            raise NotFoundError(
                message=f"Message with ID {message_id} not found",
                code="MESSAGE_NOT_FOUND",
            )

        existing = await self._message_repo.get_feedback(message_id)
        if existing:
            raise ConflictError(
                message=f"Feedback already exists for message {message_id}",
                code="FEEDBACK_EXISTS",
            )

        feedback = FeedbackEntity(
            user_id=user_id,
            message_id=message_id,
            is_positive=is_positive,
        )
        created = await self._message_repo.create_feedback(feedback)
        logger.info(
            "feedback_submitted",
            message_id=message_id,
            is_positive=is_positive,
        )
        return created

    async def get_feedback(self, message_id: int) -> FeedbackEntity | None:
        """Retrieve feedback for a message.

        Args:
            message_id: Message to get feedback for.

        Returns:
            Feedback entity if exists, None otherwise.
        """
        return await self._message_repo.get_feedback(message_id)

    @staticmethod
    def _build_search_query(
        user_message: str,
        history: list[MessageEntity],
        max_context_turns: int = 3,
    ) -> str:
        """Build a context-enriched search query for RAG vector search.

        For follow-up questions like "tell me functions in it", the raw text
        alone has weak semantic signal. This method prepends recent conversation
        context so the embedding captures the full intent.

        Example:
            history: ["What is DBMS?", "DBMS is a software..."]
            user_message: "tell me functions in it"
            result: "What is DBMS? | DBMS is a software... | tell me functions in it"

        Args:
            user_message: Current user message.
            history: Previous conversation messages.
            max_context_turns: Number of recent messages to include.

        Returns:
            Enriched query string for embedding.
        """
        if not history:
            return user_message

        # Take the last N messages for context (both user + assistant)
        recent = history[-max_context_turns:]
        context_parts = []
        for msg in recent:
            # Truncate long messages to keep embedding focused
            text = msg.content[:200] if msg.content else ""
            if text:
                context_parts.append(text)

        if not context_parts:
            return user_message

        # Combine context + current question
        return " | ".join(context_parts) + " | " + user_message
