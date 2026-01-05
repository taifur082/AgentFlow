"""Application routes."""

from app.routes.chat import router as chat_router
from app.routes.health import router as health_router
from app.routes.stream import router as stream_router
from app.routes.upload import router as upload_router

__all__ = ["chat_router", "health_router", "stream_router", "upload_router"]

