"""Service layer for AI agent operations."""

import time
from typing import Optional, Dict, Any
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from langchain_community.tools.tavily_search import TavilySearchResults
from langgraph.prebuilt import create_react_agent
from langchain_core.messages.ai import AIMessage

from app.config import settings
from app.exceptions import AgentError, TimeoutError, ModelNotFoundError
from app.logging_config import get_logger
from app.validators import validate_model_name
from app.utils.cache import response_cache
from app.utils.rag import rag_pipeline

logger = get_logger(__name__)


class AgentService:
    """Service for managing AI agents."""

    def __init__(self):
        """Initialize agent service."""
        self._llm_cache: Dict[str, Any] = {}

    def _get_llm(self, model_id: str, provider: str):
        """
        Get or create LLM instance (with caching).

        Args:
            model_id: Model identifier
            provider: Provider name (Groq or OpenAI)

        Returns:
            LLM instance
        """
        cache_key = f"{provider}:{model_id}"

        if cache_key in self._llm_cache:
            logger.debug(f"Using cached LLM: {cache_key}")
            return self._llm_cache[cache_key]

        logger.info(f"Creating new LLM instance: {cache_key}")

        try:
            if provider == "Groq":
                if not settings.groq_api_key:
                    raise AgentError("Groq API key not configured")
                llm = ChatGroq(model=model_id, api_key=settings.groq_api_key)
            elif provider == "OpenAI":
                if not settings.openai_api_key:
                    raise AgentError("OpenAI API key not configured")
                llm = ChatOpenAI(model=model_id, api_key=settings.openai_api_key)
            else:
                raise AgentError(f"Unknown provider: {provider}")

            # Cache the LLM instance
            if settings.enable_caching:
                self._llm_cache[cache_key] = llm

            return llm

        except Exception as e:
            logger.error(f"Failed to create LLM: {str(e)}", exc_info=True)
            raise AgentError(f"Failed to initialize LLM: {str(e)}")

    def get_response(
        self,
        model_id: str,
        provider: str,
        messages: list,
        allow_search: bool = False,
        system_prompt: str = "",
        conversation_id: Optional[str] = None,
        use_rag: bool = False,
    ) -> Dict[str, Any]:
        """
        Get response from AI agent.

        Args:
            model_id: Model identifier
            provider: Provider name
            messages: List of messages
            allow_search: Whether to enable web search
            system_prompt: System prompt for the agent
            conversation_id: Optional conversation ID

        Returns:
            Dictionary with response and metadata

        Raises:
            AgentError: If agent fails
            TimeoutError: If request times out
        """
        start_time = time.time()

        try:
            # Check cache first
            cache_key = (model_id, provider, tuple(messages), allow_search, system_prompt)
            cached_response = response_cache.get(*cache_key)
            if cached_response:
                logger.info(f"Cache hit for request")
                return cached_response

            # Validate model
            validate_model_name(model_id, provider)

            # Get LLM
            llm = self._get_llm(model_id, provider)

            # Setup tools
            tools = []
            search_used = False
            if allow_search:
                if not settings.tavily_api_key:
                    logger.warning("Tavily API key not configured, search disabled")
                else:
                    tools = [TavilySearchResults(max_results=settings.tavily_max_results)]
                    search_used = True

            # Create agent
            agent = create_react_agent(
                model=llm,
                tools=tools,
                state_modifier=system_prompt or "Act as an AI chatbot who is smart and friendly",
            )

            # Prepare state with RAG context if enabled
            from langchain_core.messages import HumanMessage
            rag_used = False
            if use_rag and conversation_id:
                # Get RAG context for the last message
                last_message = messages[-1] if messages else ""
                context = rag_pipeline.get_context(conversation_id, last_message)
                if context:
                    # Prepend context to the last message
                    messages_with_context = messages[:-1] + [last_message + context]
                    rag_used = True
                else:
                    messages_with_context = messages
            else:
                messages_with_context = messages

            langchain_messages = [HumanMessage(content=msg) for msg in messages_with_context]
            state = {"messages": langchain_messages}

            # Invoke agent with timeout
            try:
                response = agent.invoke(state)
            except Exception as e:
                logger.error(f"Agent invocation failed: {str(e)}", exc_info=True)
                raise AgentError(f"Agent failed to process request: {str(e)}")

            # Extract AI messages
            response_messages = response.get("messages", [])
            ai_messages = [
                msg.content
                for msg in response_messages
                if isinstance(msg, AIMessage)
            ]

            if not ai_messages:
                raise AgentError("No response from agent")

            response_text = ai_messages[-1]
            process_time = time.time() - start_time

            logger.info(
                f"Agent response generated - Model: {model_id}, "
                f"Provider: {provider}, Time: {process_time:.3f}s"
            )

            result = {
                "response": response_text,
                "conversation_id": conversation_id,
                "model_used": model_id,
                "search_used": search_used,
                "rag_used": rag_used,
                "process_time": process_time,
            }

            # Cache the response
            response_cache.set(result, *cache_key)

            return result

        except (AgentError, ModelNotFoundError, TimeoutError):
            raise
        except Exception as e:
            logger.error(f"Unexpected error in agent service: {str(e)}", exc_info=True)
            raise AgentError(f"Unexpected error: {str(e)}")

