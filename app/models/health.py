"""Health check response models."""

from typing import Dict, Any, List
from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    environment: str
    api_keys: Dict[str, Dict[str, Any]]
    models: Dict[str, List[str]]


class StatusResponse(BaseModel):
    """Status response."""

    ready: bool
    checks: Dict[str, bool]


class LivenessResponse(BaseModel):
    """Liveness check response."""

    alive: bool
    timestamp: float


