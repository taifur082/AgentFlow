"""Main FastAPI application."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.logging_config import setup_logging, get_logger
from app.middleware import LoggingMiddleware
from app.routes import chat_router, health_router, stream_router, upload_router
from app.exceptions import BaseAppException
from app.security import validate_api_keys

# Setup logging
setup_logging(settings.log_file)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting application...")
    try:
        # Validate API keys (warn but don't fail in development)
        if settings.environment == "production":
            validate_api_keys()
            logger.info("API keys validated successfully")
        else:
            api_status = settings.validate_api_keys()
            if not api_status["valid"]:
                logger.warning(
                    f"Some API keys are missing: {', '.join(api_status['missing_keys'])}"
                )
    except Exception as e:
        logger.error(f"Startup validation failed: {str(e)}")
        if settings.environment == "production":
            raise

    logger.info("Application started successfully")
    yield
    # Shutdown
    logger.info("Shutting down application...")


# Create FastAPI app
app = FastAPI(
    title="AgentFlow API",
    description="API for interacting with AI agents using LangGraph",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.environment == "development" else [],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Logging middleware
app.add_middleware(LoggingMiddleware)

# Exception handlers
@app.exception_handler(BaseAppException)
async def app_exception_handler(request, exc: BaseAppException):
    """Handle application exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.message, "status_code": exc.status_code},
    )


# Include routers
app.include_router(chat_router)
app.include_router(health_router)
app.include_router(stream_router)
app.include_router(upload_router)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "AgentFlow API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host=settings.host,
        port=settings.port,
        log_level=settings.log_level.lower(),
    )

