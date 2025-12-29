"""
Analysis endpoints
Handles chat log analysis requests
"""
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from typing import Optional

from app.core.logging_config import get_logger
from app.core.exceptions import AnalysisError, NotFoundError, QuotaExceededError
from app.core.models import (
    AnalysisRequest,
    AnalysisResponse,
    AnalysisResult,
    BaseResponse,
    ErrorResponse
)
from app.services.analysis_service import get_analysis_service
from app.services.chat_log_service import get_chat_log_service
from app.api.dependencies import get_current_user, get_current_team
from app.utils.rate_limiter import check_rate_limit
from app.db.session import get_supabase_client

logger = get_logger(__name__)

router = APIRouter(prefix="/analyses", tags=["analyses"])


@router.post("/", response_model=AnalysisResponse)
async def create_analysis(
    request: AnalysisRequest,
    background_tasks: BackgroundTasks,
    current_user: dict = Depends(get_current_user),
    current_team: dict = Depends(get_current_team)
):
    """
    Create analysis for chat log
    
    Args:
        request: Analysis request
        background_tasks: FastAPI background tasks
        current_user: Current authenticated user
        current_team: Current team
    
    Returns:
        Analysis response
    """
    try:
        # Rate limiting
        check_rate_limit(current_user["id"])
        
        # Check quota
        if current_team.get("usage_current", 0) >= current_team.get("usage_quota", 0):
            raise QuotaExceededError("Usage quota exceeded. Please upgrade your plan.")
        
        logger.info("analysis_request",
                   chat_log_id=request.chat_log_id,
                   team_id=current_team["id"],
                   user_id=current_user["id"])
        
        # Verify chat log exists
        chat_log_service = get_chat_log_service()
        chat_log = chat_log_service.get_chat_log(request.chat_log_id, current_team["id"])
        
        if not chat_log:
            raise NotFoundError("Chat log", request.chat_log_id)
        
        # Run analysis (async in background for long-running tasks)
        analysis_service = get_analysis_service()
        
        # For MVP, run synchronously
        # In production, use background tasks for long analyses
        analysis_result = await analysis_service.analyze_chat_log(
            chat_log_id=request.chat_log_id,
            team_id=current_team["id"],
            analysis_type="all",  # Generate all types
            include_recommendations=request.include_recommendations
        )
        
        logger.info("analysis_completed",
                   chat_log_id=request.chat_log_id,
                   processing_time=analysis_result.processing_time_seconds)
        
        return AnalysisResponse(
            success=True,
            message="Analysis completed successfully",
            analysis_id=f"analysis_{request.chat_log_id}",
            result=analysis_result
        )
        
    except QuotaExceededError as e:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail={"error": str(e)}
        )
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": str(e)}
        )
    except AnalysisError as e:
        logger.error("analysis_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": str(e)}
        )
    except Exception as e:
        logger.error("analysis_unexpected_error", error=str(e), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Analysis failed"}
        )


@router.get("/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis(
    analysis_id: str,
    current_user: dict = Depends(get_current_user),
    current_team: dict = Depends(get_current_team)
):
    """
    Get analysis by ID
    
    Args:
        analysis_id: Analysis ID
        current_user: Current authenticated user
        current_team: Current team
    
    Returns:
        Analysis response
    """
    try:
        logger.info("get_analysis_request",
                   analysis_id=analysis_id,
                   team_id=current_team["id"])
        
        # Fetch from database
        supabase = get_supabase_client()
        
        # First, get the analysis
        analysis_response = supabase.table("analyses").select("*").eq("id", analysis_id).execute()
        
        if not analysis_response.data or len(analysis_response.data) == 0:
            raise NotFoundError("Analysis", analysis_id)
        
        analysis_data = analysis_response.data[0]
        
        # Verify chat log belongs to team
        chat_log_response = supabase.table("chat_logs").select("team_id").eq("id", analysis_data["chat_log_id"]).execute()
        
        if not chat_log_response.data or chat_log_response.data[0]["team_id"] != current_team["id"]:
            raise NotFoundError("Analysis", analysis_id)
        
        # Build response
        from app.core.models import ChatInsights, AnalysisResult
        from datetime import datetime
        
        insights_data = analysis_data.get("insights", {})
        insights = ChatInsights(
            sentiment=insights_data.get("sentiment", "neutral"),
            intent=insights_data.get("intent", "information_seeking"),
            topics=insights_data.get("topics", []),
            pain_points=insights_data.get("pain_points", []),
            key_phrases=insights_data.get("key_phrases", []),
            buyer_signals=insights_data.get("buyer_signals", {}),
            confidence_score=insights_data.get("confidence_score", 0.5)
        )
        
        analysis_result = AnalysisResult(
            chat_log_id=analysis_data["chat_log_id"],
            insights=insights,
            recommendations=analysis_data.get("recommendations", []),
            processing_time_seconds=analysis_data.get("processing_time_seconds", 0.0),
            model_used=analysis_data.get("model_used", "unknown"),
            tokens_used=analysis_data.get("tokens_used"),
            cost_usd=analysis_data.get("cost_usd"),
            generated_agent=analysis_data.get("generated_agent"),
            microsite_content=analysis_data.get("microsite_content"),
            outreach_sequence=analysis_data.get("outreach_sequence"),
            status="completed",
            created_at=datetime.fromisoformat(analysis_data["created_at"].replace("Z", "+00:00")) if analysis_data.get("created_at") else None
        )
        
        return AnalysisResponse(
            success=True,
            message="Analysis retrieved successfully",
            analysis_id=analysis_id,
            result=analysis_result
        )
        
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": str(e)}
        )
    except Exception as e:
        logger.error("get_analysis_error", error=str(e), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Failed to get analysis"}
        )

