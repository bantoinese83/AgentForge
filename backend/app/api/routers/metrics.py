"""
Metrics endpoints
Handles agent and team metrics
"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import Dict

from app.core.logging_config import get_logger
from app.core.exceptions import NotFoundError
from app.core.models import AgentMetrics, TeamMetrics, BaseResponse
from app.core.profiling import get_performance_monitor
from app.api.dependencies import get_current_user, get_current_team
from app.db.session import get_supabase_client

logger = get_logger(__name__)

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get("/agents/{agent_id}", response_model=AgentMetrics)
async def get_agent_metrics(
    agent_id: str,
    current_user: Dict[str, str] = Depends(get_current_user),
    current_team: Dict[str, str] = Depends(get_current_team),
) -> AgentMetrics:
    """
    Get metrics for a specific agent.
    
    Args:
        agent_id: Agent ID
        current_user: Current authenticated user information
        current_team: Current team information
    
    Returns:
        Agent metrics
    
    Raises:
        HTTPException: If agent not found or access denied
    """
    try:
        logger.info(
            "get_agent_metrics_request",
            agent_id=agent_id,
            team_id=current_team["id"],
        )

        supabase = get_supabase_client()

        # Verify agent belongs to team
        agent_response = (
            supabase.table("agents")
            .select("team_id")
            .eq("id", agent_id)
            .execute()
        )

        if not agent_response.data or agent_response.data[0]["team_id"] != current_team["id"]:
            raise NotFoundError("Agent", agent_id)

        # Get metrics
        metrics_response = (
            supabase.table("agent_metrics")
            .select("*")
            .eq("agent_id", agent_id)
            .execute()
        )

        if not metrics_response.data or len(metrics_response.data) == 0:
            # Return default metrics if none exist
            from datetime import datetime

            return AgentMetrics(
                agent_id=agent_id,
                total_queries=0,
                resolved_queries=0,
                resolution_rate=0.0,
                avg_response_time_ms=0.0,
                total_cost_usd=0.0,
                user_satisfaction_score=None,
                last_updated=datetime.utcnow(),
            )

        metrics_data = metrics_response.data[0]
        from datetime import datetime

        return AgentMetrics(
            agent_id=metrics_data["agent_id"],
            total_queries=metrics_data.get("total_queries", 0),
            resolved_queries=metrics_data.get("resolved_queries", 0),
            resolution_rate=metrics_data.get("resolution_rate", 0.0),
            avg_response_time_ms=metrics_data.get("avg_response_time_ms", 0.0),
            total_cost_usd=metrics_data.get("total_cost_usd", 0.0),
            user_satisfaction_score=metrics_data.get("user_satisfaction_score"),
            last_updated=datetime.fromisoformat(
                metrics_data["last_updated"].replace("Z", "+00:00")
            ),
        )

    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": str(e)},
        )
    except Exception as e:
        logger.error("get_agent_metrics_error", error=str(e), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Failed to get agent metrics"},
        )


@router.get("/team", response_model=TeamMetrics)
async def get_team_metrics(
    current_user: Dict[str, str] = Depends(get_current_user),
    current_team: Dict[str, str] = Depends(get_current_team),
) -> TeamMetrics:
    """
    Get metrics for the current team.
    
    Args:
        current_user: Current authenticated user information
        current_team: Current team information
    
    Returns:
        Team metrics
    
    Raises:
        HTTPException: If team not found or access denied
    """
    try:
        logger.info("get_team_metrics_request", team_id=current_team["id"])

        supabase = get_supabase_client()

        # Get team data
        team_response = (
            supabase.table("teams").select("*").eq("id", current_team["id"]).execute()
        )

        if not team_response.data:
            raise NotFoundError("Team", current_team["id"])

        team_data = team_response.data[0]

        # Count agents using efficient queries
        agents_response = (
            supabase.table("agents")
            .select("id, status")
            .eq("team_id", current_team["id"])
            .execute()
        )
        agents_list = agents_response.data or []
        total_agents = len(agents_list)
        active_agents = sum(1 for a in agents_list if a.get("status") == "active")

        # Count analyses - optimized query
        chat_logs_response = (
            supabase.table("chat_logs")
            .select("id")
            .eq("team_id", current_team["id"])
            .execute()
        )
        chat_log_ids = {cl["id"] for cl in (chat_logs_response.data or [])}

        analyses_response = (
            supabase.table("analyses").select("chat_log_id").execute()
        )
        total_analyses = sum(
            1
            for a in (analyses_response.data or [])
            if a.get("chat_log_id") in chat_log_ids
        )

        # Calculate usage percentage
        usage_quota = team_data.get("usage_quota", 1000)
        usage_current = team_data.get("usage_current", 0)
        usage_percentage = (
            (usage_current / usage_quota * 100) if usage_quota > 0 else 0.0
        )

        # Estimate monthly cost (simplified)
        monthly_cost = total_analyses * 0.50  # $0.50 per analysis estimate

        # Estimate savings (80% resolution rate * $50/hour * hours saved)
        hours_saved = total_analyses * 0.8 * 0.5  # 0.5 hours per resolved query
        savings_estimate = hours_saved * 50.0  # $50/hour

        return TeamMetrics(
            team_id=current_team["id"],
            total_agents=total_agents,
            active_agents=active_agents,
            total_analyses=total_analyses,
            usage_percentage=round(usage_percentage, 2),
            monthly_cost_usd=round(monthly_cost, 2),
            savings_estimate_usd=round(savings_estimate, 2),
        )

    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": str(e)},
        )
    except Exception as e:
        logger.error("get_team_metrics_error", error=str(e), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Failed to get team metrics"},
        )


@router.get("/performance", response_model=Dict[str, Dict[str, float]])
async def get_performance_metrics(
    current_user: Dict[str, str] = Depends(get_current_user),
) -> Dict[str, Dict[str, float]]:
    """
    Get performance metrics for monitoring.
    
    Args:
        current_user: Current authenticated user information
    
    Returns:
        Performance statistics for all operations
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
