"""
Agent endpoints
Handles agent generation and management
"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional

from app.core.logging_config import get_logger
from app.core.exceptions import NotFoundError, AgentGenerationError
from app.core.models import (
    GeneratedAgentResponse,
    GeneratedAgentCreate,
    BaseResponse
)
from app.api.dependencies import get_current_user, get_current_team
from app.db.session import get_supabase_client

logger = get_logger(__name__)

router = APIRouter(prefix="/agents", tags=["agents"])


@router.post("/", response_model=GeneratedAgentResponse)
async def create_agent(
    agent_data: GeneratedAgentCreate,
    current_user: dict = Depends(get_current_user),
    current_team: dict = Depends(get_current_team)
):
    """
    Create a new agent
    
    Args:
        agent_data: Agent creation data
        current_user: Current authenticated user
        current_team: Current team
    
    Returns:
        Generated agent response
    """
    try:
        logger.info("agent_creation_request",
                   agent_name=agent_data.name,
                   agent_type=agent_data.type.value,
                   team_id=current_team["id"])
        
        # For MVP, return mock response
        # In production, implement full agent creation
        import uuid
        from datetime import datetime
        
        agent_id = str(uuid.uuid4())
        
        return GeneratedAgentResponse(
            id=agent_id,
            team_id=current_team["id"],
            name=agent_data.name,
            type=agent_data.type,
            description=agent_data.description,
            status="draft",
            prompt_template=agent_data.config.system_prompt or "You are a helpful assistant.",
            config=agent_data.config,
            performance_metrics={},
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
    except Exception as e:
        logger.error("agent_creation_error", error=str(e), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Failed to create agent"}
        )


@router.get("/{agent_id}", response_model=GeneratedAgentResponse)
async def get_agent(
    agent_id: str,
    current_user: dict = Depends(get_current_user),
    current_team: dict = Depends(get_current_team)
):
    """
    Get agent by ID
    
    Args:
        agent_id: Agent ID
        current_user: Current authenticated user
        current_team: Current team
    
    Returns:
        Agent response
    """
    try:
        supabase = get_supabase_client()
        response = supabase.table("agents").select("*").eq("id", agent_id).eq("team_id", current_team["id"]).execute()
        
        if not response.data or len(response.data) == 0:
            raise NotFoundError("Agent", agent_id)
        
        # Convert to response model
        data = response.data[0]
        from datetime import datetime
        
        return GeneratedAgentResponse(
            id=data["id"],
            team_id=data["team_id"],
            name=data["name"],
            type=data["type"],
            description=data.get("description"),
            status=data["status"],
            prompt_template=data.get("prompt_template", ""),
            config=data.get("config", {}),
            performance_metrics=data.get("performance_metrics", {}),
            created_at=datetime.fromisoformat(data["created_at"].replace("Z", "+00:00")),
            updated_at=datetime.fromisoformat(data["updated_at"].replace("Z", "+00:00"))
        )
        
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": str(e)}
        )
    except Exception as e:
        logger.error("get_agent_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Failed to get agent"}
        )


@router.get("/", response_model=List[GeneratedAgentResponse])
async def list_agents(
    limit: int = 50,
    offset: int = 0,
    current_user: dict = Depends(get_current_user),
    current_team: dict = Depends(get_current_team)
):
    """
    List agents for team
    
    Args:
        limit: Maximum number of results
        offset: Offset for pagination
        current_user: Current authenticated user
        current_team: Current team
    
    Returns:
        List of agent responses
    """
    try:
        supabase = get_supabase_client()
        response = supabase.table("agents").select("*").eq("team_id", current_team["id"]).limit(min(limit, 100)).offset(max(offset, 0)).execute()
        
        agents = []
        from datetime import datetime
        
        for data in response.data or []:
            agents.append(GeneratedAgentResponse(
                id=data["id"],
                team_id=data["team_id"],
                name=data["name"],
                type=data["type"],
                description=data.get("description"),
                status=data["status"],
                prompt_template=data.get("prompt_template", ""),
                config=data.get("config", {}),
                performance_metrics=data.get("performance_metrics", {}),
                created_at=datetime.fromisoformat(data["created_at"].replace("Z", "+00:00")),
                updated_at=datetime.fromisoformat(data["updated_at"].replace("Z", "+00:00"))
            ))
        
        return agents
        
    except Exception as e:
        logger.error("list_agents_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Failed to list agents"}
        )


@router.delete("/{agent_id}", response_model=BaseResponse)
async def delete_agent(
    agent_id: str,
    current_user: dict = Depends(get_current_user),
    current_team: dict = Depends(get_current_team)
):
    """
    Delete agent
    
    Args:
        agent_id: Agent ID
        current_user: Current authenticated user
        current_team: Current team
    
    Returns:
        Success response
    """
    try:
        supabase = get_supabase_client()
        response = supabase.table("agents").delete().eq("id", agent_id).eq("team_id", current_team["id"]).execute()
        
        if not response.data:
            raise NotFoundError("Agent", agent_id)
        
        return BaseResponse(
            success=True,
            message="Agent deleted successfully"
        )
        
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": str(e)}
        )
    except Exception as e:
        logger.error("delete_agent_error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Failed to delete agent"}
        )

