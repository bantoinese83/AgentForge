"""
Database session management using Supabase
Provides database connection and session handling
"""
from typing import Generator
from supabase import create_client, Client
from app.core.config import settings
from app.core.logging_config import get_logger

logger = get_logger(__name__)

# Global Supabase client
_supabase_client: Client | None = None


def get_supabase_client() -> Client:
    """
    Get or create Supabase client instance
    
    Returns:
        Supabase client
    """
    global _supabase_client
    
    if _supabase_client is None:
        try:
            _supabase_client = create_client(
                settings.supabase_url,
                settings.supabase_key
            )
            logger.info("supabase_client_initialized")
        except Exception as e:
            logger.error("supabase_client_init_failed", error=str(e))
            raise
    
    return _supabase_client


def get_supabase_admin_client() -> Client:
    """
    Get Supabase admin client with service key
    
    Returns:
        Supabase admin client
    """
    try:
        return create_client(
            settings.supabase_url,
            settings.supabase_service_key
        )
    except Exception as e:
        logger.error("supabase_admin_client_init_failed", error=str(e))
        raise


# Dependency for FastAPI
def get_db() -> Generator[Client, None, None]:
    """
    Database dependency for FastAPI routes
    
    Yields:
        Supabase client
    """
    client = get_supabase_client()
    try:
        yield client
    except Exception as e:
        logger.error("database_session_error", error=str(e))
        raise
    finally:
        # Supabase client handles connection pooling internally
        pass

