"""Chat endpoint routes."""

from fastapi import APIRouter, HTTPException, Request, Depends
from typing import Optional

from app.models.request import RequestState, ChatResponse, ErrorResponse
from app.services.agent_service import AgentService
from app.exceptions import (
    BaseAppException,
    ValidationError,
    RateLimitError,
    AgentError,
)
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


@router.post("", response_model=ChatResponse)
async def chat_endpoint(
    request: RequestState,
    http_request: Request,
) -> ChatResponse:
    """
    Chat endpoint to interact with AI agents.

    Args:
        request: Chat request with model, messages, etc.
        http_request: FastAPI request object for IP extraction

    Returns:
        ChatResponse with agent response

    Raises:
        HTTPException: For various error conditions
    """
    client_ip = get_client_ip(http_request)

    try:
        # Rate limiting
        allowed, rate_info = rate_limiter.check_rate_limit(client_ip)
        if not allowed:
            logger.warning(f"Rate limit exceeded for IP: {client_ip}")
            raise RateLimitError(
                f"Rate limit exceeded. Limit: {rate_info['minute_limit']}/min, "
                f"{rate_info['hour_limit']}/hour"
            )

        # Validate model
        validate_model_name(request.model_name, request.model_provider)

        # Get response from agent (run in thread pool for async)
        import asyncio
        result = await asyncio.to_thread(
            agent_service.get_response,
            request.model_name,
            request.model_provider,
            request.messages,
            request.allow_search,
            request.system_prompt,
            request.conversation_id,
            request.use_rag,
        )

        return ChatResponse(
            response=result["response"],
            conversation_id=result.get("conversation_id"),
            model_used=result["model_used"],
            search_used=result.get("search_used", False),
            rag_used=result.get("rag_used", False),
        )

    except RateLimitError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except ValidationError as e:
        logger.warning(f"Validation error: {str(e)}")
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except AgentError as e:
        logger.error(f"Agent error: {str(e)}")
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except BaseAppException as e:
        logger.error(f"Application error: {str(e)}")
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred. Please try again later.",
        )

