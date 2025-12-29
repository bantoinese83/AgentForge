"""
Health check endpoints
"""
from fastapi import APIRouter
from datetime import datetime
from typing import Dict, Any

from app.core.logging_config import get_logger
from app.core.config import settings
from app.db.session import get_supabase_client

logger = get_logger(__name__)

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/")
async def health_check() -> Dict[str, Any]:
    """
    Basic health check endpoint
    
    Returns:
        Health status
    """
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "environment": settings.environment,
        "version": "1.0.0"
    }


@router.get("/ready")
async def readiness_check() -> Dict[str, Any]:
    """
    Readiness check - verifies all dependencies
    
    Returns:
        Readiness status with dependency checks
    """
    checks = {
        "database": False,
        "openai": bool(settings.openai_api_key),
        "anthropic": bool(settings.anthropic_api_key),
        "pinecone": bool(settings.pinecone_api_key),
    }
    
    # Check database connection
    try:
        supabase = get_supabase_client()
        # Simple query to test connection
        supabase.table("chat_logs").select("id").limit(1).execute()
        checks["database"] = True
    except Exception as e:
        logger.warning("database_check_failed", error=str(e))
        checks["database"] = False
    
    all_ready = all(checks.values())
    
    return {
        "status": "ready" if all_ready else "not_ready",
        "checks": checks,
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/live")
async def liveness_check() -> Dict[str, Any]:
    """
    Liveness check - verifies application is running
    
    Returns:
        Liveness status
    """
    return {
        "status": "alive",
        "timestamp": datetime.utcnow().isoformat()
    }

