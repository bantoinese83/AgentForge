"""
FastAPI application entry point.

Main application setup with middleware, routers, and error handling.
"""
from contextlib import asynccontextmanager
from typing import Any, Dict

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routers import agents, analyses, chat_logs, health, metrics, performance
from app.core.config import settings
from app.core.exceptions import AgentForgeException, handle_exception
from app.core.logging_config import configure_logging, get_logger
from app.core.sentry_config import init_sentry
from app.core.middleware import LoggingMiddleware, SecurityHeadersMiddleware

# Configure logging first
configure_logging()
init_sentry()  # Initialize Sentry for production error tracking
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> Any:
    """
    Application lifespan context manager.
    
    Handles startup and shutdown events for the FastAPI application.
    
    Args:
        app: FastAPI application instance
    
    Yields:
        None
    """
    # Startup
    logger.info(
        "application_starting",
        environment=settings.environment,
        version="1.0.0",
    )

    yield

    # Shutdown
    logger.info("application_shutting_down")


# Create FastAPI app
app = FastAPI(
    title="AgentForge API",
    description="Transform customer support chat logs into production-ready AI agents",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom middleware
app.add_middleware(LoggingMiddleware)
app.add_middleware(SecurityHeadersMiddleware)

# Include routers
app.include_router(health.router)
app.include_router(chat_logs.router)
app.include_router(analyses.router)
app.include_router(agents.router)
app.include_router(metrics.router)
app.include_router(performance.router)


# Global exception handler
@app.exception_handler(AgentForgeException)
async def agentforge_exception_handler(
    request: Request, exc: AgentForgeException
) -> JSONResponse:
    """
    Handle custom AgentForge exceptions.
    
    Args:
        request: FastAPI request object
        exc: AgentForge exception instance
    
    Returns:
        JSON response with error details
    """
    http_exception = handle_exception(exc)
    request_id = getattr(request.state, "request_id", "unknown")
    
    return JSONResponse(
        status_code=http_exception.status_code,
        content=http_exception.detail,
        headers={"X-Request-ID": request_id},
    )


@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request, exc: Exception
) -> JSONResponse:
    """
    Handle all unhandled exceptions.
    
    Args:
        request: FastAPI request object
        exc: Exception instance
    
    Returns:
        JSON response with generic error message
    """
    request_id = getattr(request.state, "request_id", "unknown")
    
    logger.error(
        "unhandled_exception",
        error=str(exc),
        error_type=type(exc).__name__,
        path=request.url.path,
        request_id=request_id,
        exc_info=True,
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal server error",
            "message": "An unexpected error occurred",
            "request_id": request_id,
        },
        headers={"X-Request-ID": request_id},
    )


@app.get("/", response_model=Dict[str, Any])
async def root() -> Dict[str, Any]:
    """
    Root endpoint.
    
    Returns:
        API information and status
    """
    return {
        "name": "AgentForge API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "health": "/health",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.is_development,
        log_level=settings.log_level.lower(),
    )

