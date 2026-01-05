"""Health check routes."""

from fastapi import APIRouter
from app.models.health import HealthResponse, StatusResponse, LivenessResponse
from app.health import get_health_status, get_readiness_status, get_liveness_status

router = APIRouter(prefix="/health", tags=["health"])


@router.get("", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """
    Health check endpoint.

    Returns:
        Health status information
    """
    status = get_health_status()
    return HealthResponse(**status)


@router.get("/ready", response_model=StatusResponse)
async def readiness_check() -> StatusResponse:
    """
    Readiness check endpoint.

    Returns:
        Readiness status
    """
    status = get_readiness_status()
    return StatusResponse(**status)


@router.get("/live", response_model=LivenessResponse)
async def liveness_check() -> LivenessResponse:
    """
    Liveness check endpoint.

    Returns:
        Liveness status
    """
    status = get_liveness_status()
    return LivenessResponse(**status)


