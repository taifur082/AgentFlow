"""Streaming chat endpoint routes."""

from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from sse_starlette.sse import EventSourceResponse
import json
import asyncio
from typing import AsyncGenerator

from app.models.request import RequestState
from app.services.agent_service import AgentService
from app.exceptions import BaseAppException, ValidationError, RateLimitError, AgentError
from app.validators import validate_model_name
from app.rate_limit import rate_limiter
from app.logging_config import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])

# Service instance
agent_service = AgentService()


def get_client_ip(request: Request) -> str:
    """Get client IP address."""
    if request.client:
        return request.client.host
    return "unknown"


async def stream_agent_response(
    model_id: str,
    provider: str,
    messages: list,
    allow_search: bool,
    system_prompt: str,
    conversation_id: str = None,
) -> AsyncGenerator[str, None]:
    """
    Stream agent response.

    Args:
        model_id: Model identifier
        provider: Provider name
        messages: List of messages
        allow_search: Whether to enable search
        system_prompt: System prompt
        conversation_id: Optional conversation ID

    Yields:
        JSON strings with response chunks
    """
    try:
        # For now, we'll simulate streaming by chunking the response
        # In a real implementation, you'd use the agent's streaming capabilities
        result = agent_service.get_response(
            model_id=model_id,
            provider=provider,
            messages=messages,
            allow_search=allow_search,
            system_prompt=system_prompt,
            conversation_id=conversation_id,
        )

        response_text = result["response"]

        # Simulate streaming by sending chunks
        chunk_size = 10
        for i in range(0, len(response_text), chunk_size):
            chunk = response_text[i : i + chunk_size]
            data = {
                "chunk": chunk,
                "done": False,
            }
            yield f"data: {json.dumps(data)}\n\n"
            await asyncio.sleep(0.05)  # Small delay to simulate streaming

        # Send final message
        final_data = {
            "chunk": "",
            "done": True,
            "conversation_id": conversation_id,
            "model_used": result["model_used"],
            "search_used": result.get("search_used", False),
        }
        yield f"data: {json.dumps(final_data)}\n\n"

    except Exception as e:
        logger.error(f"Streaming error: {str(e)}", exc_info=True)
        error_data = {"error": str(e), "done": True}
        yield f"data: {json.dumps(error_data)}\n\n"


@router.post("/stream")
async def stream_chat_endpoint(
    request: RequestState,
    http_request: Request,
) -> EventSourceResponse:
    """
    Streaming chat endpoint.

    Args:
        request: Chat request
        http_request: FastAPI request object

    Returns:
        EventSourceResponse with streaming data
    """
    client_ip = get_client_ip(http_request)

    try:
        # Rate limiting
        allowed, rate_info = rate_limiter.check_rate_limit(client_ip)
        if not allowed:
            logger.warning(f"Rate limit exceeded for IP: {client_ip}")
            raise RateLimitError(
                f"Rate limit exceeded. Limit: {rate_info['minute_limit']}/min"
            )

        # Validate model
        validate_model_name(request.model_name, request.model_provider)

        # Return streaming response
        # Note: For true streaming, we'd need to use agent's streaming capabilities
        # This is a simplified version
        return EventSourceResponse(
            stream_agent_response(
                model_id=request.model_name,
                provider=request.model_provider,
                messages=request.messages,
                allow_search=request.allow_search,
                system_prompt=request.system_prompt,
                conversation_id=request.conversation_id,
            )
        )

    except (RateLimitError, ValidationError, AgentError) as e:
        logger.error(f"Streaming endpoint error: {str(e)}")
        async def error_stream():
            error_data = {"error": str(e), "done": True}
            yield f"data: {json.dumps(error_data)}\n\n"
        return EventSourceResponse(error_stream())
    except Exception as e:
        logger.error(f"Unexpected streaming error: {str(e)}", exc_info=True)
        async def error_stream():
            error_data = {"error": "An unexpected error occurred", "done": True}
            yield f"data: {json.dumps(error_data)}\n\n"
        return EventSourceResponse(error_stream())

