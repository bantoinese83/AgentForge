"""
Performance monitoring endpoints.
Provides access to performance metrics and profiling data.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import Dict

from app.core.logging_config import get_logger
from app.core.profiling import get_performance_monitor
from app.core.cache import (
    get_chat_log_cache,
    get_analysis_cache,
    get_insights_cache,
)
from app.api.dependencies import get_current_user

logger = get_logger(__name__)

router = APIRouter(prefix="/performance", tags=["performance"])


@router.get("/metrics", response_model=Dict[str, Dict[str, float]])
async def get_performance_metrics(
    current_user: Dict[str, str] = Depends(get_current_user),
) -> Dict[str, Dict[str, float]]:
    """
    Get performance metrics for all operations.
    
    Args:
        current_user: Current authenticated user information
    
    Returns:
        Performance statistics dictionary
    """
    try:
        monitor = get_performance_monitor()
        stats = monitor.get_all_stats()
        return stats
    except Exception as e:
        logger.error("get_performance_metrics_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Failed to get performance metrics"},
        )


@router.get("/cache/stats", response_model=Dict[str, Dict[str, int]])
async def get_cache_stats(
    current_user: Dict[str, str] = Depends(get_current_user),
) -> Dict[str, Dict[str, int]]:
    """
    Get cache statistics.
    
    Args:
        current_user: Current authenticated user information
    
    Returns:
        Cache statistics for all cache instances
    """
    try:
        return {
            "chat_log_cache": {
                "size": get_chat_log_cache().size(),
                "max_size": 64,
            },
            "analysis_cache": {
                "size": get_analysis_cache().size(),
                "max_size": 32,
            },
            "insights_cache": {
                "size": get_insights_cache().size(),
                "max_size": 128,
            },
        }
    except Exception as e:
        logger.error("get_cache_stats_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Failed to get cache stats"},
        )


@router.post("/cache/clear")
async def clear_cache(
    cache_type: str = "all",
    current_user: Dict[str, str] = Depends(get_current_user),
) -> Dict[str, str]:
    """
    Clear cache(s) for performance testing.
    
    Args:
        cache_type: Type of cache to clear ("chat_log", "analysis", "insights", "all")
        current_user: Current authenticated user information
    
    Returns:
        Success message
    """
    try:
        if cache_type == "all" or cache_type == "chat_log":
            get_chat_log_cache().clear()
        if cache_type == "all" or cache_type == "analysis":
            get_analysis_cache().clear()
        if cache_type == "all" or cache_type == "insights":
            get_insights_cache().clear()

        return {"message": f"Cache {cache_type} cleared successfully"}
    except Exception as e:
        logger.error("clear_cache_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Failed to clear cache"},
        )

