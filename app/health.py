"""Health check and status endpoints."""

from typing import Dict, Any
from app.config import settings
from app.security import check_api_key_health
from app.logging_config import get_logger

logger = get_logger(__name__)


def get_health_status() -> Dict[str, Any]:
    """
    Get health status of the service.

    Returns:
        Dictionary with health status information
    """
    api_keys = check_api_key_health()
    all_keys_configured = all(
        key_info["configured"] for key_info in api_keys.values()
    )

    return {
        "status": "healthy" if all_keys_configured else "degraded",
        "environment": settings.environment,
        "api_keys": api_keys,
        "models": {
            "groq": settings.allowed_models_groq,
            "openai": settings.allowed_models_openai,
        },
    }


def get_readiness_status() -> Dict[str, Any]:
    """
    Get readiness status (whether service is ready to accept requests).

    Returns:
        Dictionary with readiness status
    """
    api_keys = check_api_key_health()
    all_keys_configured = all(
        key_info["configured"] for key_info in api_keys.values()
    )

    return {
        "ready": all_keys_configured,
        "checks": {
            "api_keys": all_keys_configured,
            "config": True,
        },
    }


def get_liveness_status() -> Dict[str, Any]:
    """
    Get liveness status (whether service is alive).

    Returns:
        Dictionary with liveness status
    """
    return {
        "alive": True,
        "timestamp": __import__("time").time(),
    }


