"""Security utilities for API key management and validation."""

import os
from typing import Dict, Optional
from app.config import settings
from app.exceptions import APIKeyError
from app.logging_config import get_logger

logger = get_logger(__name__)


def validate_api_keys() -> Dict[str, bool]:
    """
    Validate that all required API keys are set.

    Returns:
        Dictionary with validation status for each API key

    Raises:
        APIKeyError: If required API keys are missing
    """
    validation = settings.validate_api_keys()

    if not validation["valid"]:
        missing = ", ".join(validation["missing_keys"])
        error_msg = f"Missing required API keys: {missing}"
        logger.error(error_msg)
        raise APIKeyError(error_msg)

    return {
        "groq": bool(settings.groq_api_key),
        "openai": bool(settings.openai_api_key),
        "tavily": bool(settings.tavily_api_key),
    }


def get_api_key(provider: str) -> Optional[str]:
    """
    Get API key for a provider.

    Args:
        provider: Provider name (groq, openai, tavily)

    Returns:
        API key or None if not set
    """
    provider_lower = provider.lower()
    if provider_lower == "groq":
        return settings.groq_api_key
    elif provider_lower == "openai":
        return settings.openai_api_key
    elif provider_lower == "tavily":
        return settings.tavily_api_key
    else:
        logger.warning(f"Unknown provider: {provider}")
        return None


def check_api_key_health() -> Dict[str, Dict[str, any]]:
    """
    Check health status of API keys.

    Returns:
        Dictionary with health status for each API key
    """
    return {
        "groq": {
            "configured": bool(settings.groq_api_key),
            "key_length": len(settings.groq_api_key) if settings.groq_api_key else 0,
        },
        "openai": {
            "configured": bool(settings.openai_api_key),
            "key_length": len(settings.openai_api_key) if settings.openai_api_key else 0,
        },
        "tavily": {
            "configured": bool(settings.tavily_api_key),
            "key_length": len(settings.tavily_api_key) if settings.tavily_api_key else 0,
        },
    }


