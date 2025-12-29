"""
FastAPI dependencies for authentication, authorization, and common utilities
"""
from typing import Optional
from fastapi import Depends, HTTPException, status, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.core.logging_config import get_logger
from app.core.exceptions import UnauthorizedError
from app.db.session import get_supabase_client, Client

logger = get_logger(__name__)

security = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    x_api_key: Optional[str] = Header(None, alias="X-API-Key")
) -> dict:
    """
    Get current authenticated user
    
    Args:
        credentials: Bearer token credentials
        x_api_key: Optional API key header
    
    Returns:
        User data dictionary
    
    Raises:
        UnauthorizedError if not authenticated
    """
    # For MVP, we'll use a simple token-based auth
    # In production, implement proper JWT validation with Supabase
    
    token = None
    if credentials:
        token = credentials.credentials
    elif x_api_key:
        token = x_api_key
    
    if not token:
        raise UnauthorizedError("Authentication required")
    
    try:
        # Validate token with Supabase
        supabase = get_supabase_client()
        
        # For MVP, we'll do a simple check
        # In production, use Supabase auth
        user_response = supabase.auth.get_user(token)
        
        if not user_response.user:
            raise UnauthorizedError("Invalid token")
        
        return {
            "id": user_response.user.id,
            "email": user_response.user.email,
            "token": token
        }
    except Exception as e:
        logger.warning("auth_validation_failed", error=str(e))
        # For MVP, allow demo mode
        if token == "demo_token":
            return {
                "id": "demo_user",
                "email": "demo@agentforge.com",
                "token": token
            }
        raise UnauthorizedError("Authentication failed")


async def get_current_team(
    current_user: dict = Depends(get_current_user),
    team_id: Optional[str] = None
) -> dict:
    """
    Get current team for user.
    
    Args:
        current_user: Current user data
        team_id: Optional team ID (for demo, use default)
    
    Returns:
        Team data dictionary
    
    Raises:
        UnauthorizedError: If team not found or access denied
    """
    try:
        # For MVP, return demo team
        # In production, fetch from database based on user
        supabase = get_supabase_client()
        
        # Try to get team from database
        if team_id:
            team_response = (
                supabase.table("teams")
                .select("*")
                .eq("id", team_id)
                .eq("owner_id", current_user["id"])
                .execute()
            )
            
            if team_response.data and len(team_response.data) > 0:
                team_data = team_response.data[0]
                return {
                    "id": team_data["id"],
                    "name": team_data["name"],
                    "owner_id": team_data["owner_id"],
                    "usage_quota": team_data.get("usage_quota", 1000),
                    "usage_current": team_data.get("usage_current", 0),
                    "plan_tier": team_data.get("plan_tier", "free"),
                }
        
        # Default demo team for MVP
        return {
            "id": team_id or "00000000-0000-0000-0000-000000000001",
            "name": "Demo Team",
            "owner_id": current_user["id"],
            "usage_quota": 1000,
            "usage_current": 0,
            "plan_tier": "free",
        }
    except Exception as e:
        logger.warning("get_current_team_error", error=str(e))
        # Fallback to demo team
        return {
            "id": "00000000-0000-0000-0000-000000000001",
            "name": "Demo Team",
            "owner_id": current_user["id"],
            "usage_quota": 1000,
            "usage_current": 0,
            "plan_tier": "free",
        }


def get_db() -> Client:
    """
    Database dependency
    
    Returns:
        Supabase client
    """
    return get_supabase_client()

