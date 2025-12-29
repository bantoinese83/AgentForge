"""
Application configuration using Pydantic Settings
Handles environment variables and application settings
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # API Keys
    openai_api_key: str
    anthropic_api_key: str
    pinecone_api_key: str
    pinecone_env: str
    pinecone_index_name: str = "agentforge"
    
    # Database
    supabase_url: str
    supabase_key: str
    supabase_service_key: str
    
    # Stripe
    stripe_secret_key: str
    stripe_publishable_key: Optional[str] = None
    stripe_webhook_secret: Optional[str] = None
    
    # Application
    frontend_url: str = "http://localhost:3000"
    backend_url: str = "http://localhost:8000"
    environment: str = "development"
    log_level: str = "INFO"
    debug: bool = False
    
    # Security
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    allowed_hosts: list[str] = ["*"]  # Restrict in production
    trusted_proxies: list[str] = []  # Add proxy IPs in production
    
    # File Upload
    max_upload_size: int = 10 * 1024 * 1024  # 10MB
    allowed_file_types: list[str] = [".txt", ".csv", ".json", ".pdf"]
    upload_dir: str = "./uploads"
    
    # Rate Limiting
    rate_limit_per_minute: int = 60
    rate_limit_per_hour: int = 1000
    
    # Agent Configuration
    default_model: str = "gpt-4o-mini"
    fallback_model: str = "claude-3-haiku-20240307"
    max_tokens: int = 4000
    temperature: float = 0.7
    
    # LangGraph
    max_iterations: int = 50
    recursion_limit: int = 100
    
    # Monitoring
    enable_metrics: bool = True
    metrics_port: int = 9090
    sentry_dsn: Optional[str] = None  # Error tracking
    enable_sentry: bool = False
    
    # Production Settings
    workers: int = 4  # Uvicorn workers
    max_connections: int = 1000
    timeout_keep_alive: int = 5
    log_access: bool = True
    log_format: str = "json"  # json or text
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    def __init__(self, **kwargs) -> None:
        """
        Initialize settings with validation.
        
        Args:
            **kwargs: Settings values
        
        Raises:
            ValueError: If required API keys are missing
        """
        super().__init__(**kwargs)
        # Validate critical settings
        if not self.openai_api_key and not self.anthropic_api_key:
            raise ValueError(
                "At least one LLM API key (OpenAI or Anthropic) must be provided"
            )
    
    @property
    def is_production(self) -> bool:
        """Check if running in production"""
        return self.environment.lower() == "production"
    
    @property
    def is_development(self) -> bool:
        """Check if running in development"""
        return self.environment.lower() == "development"
    
    @property
    def cors_origins(self) -> list[str]:
        """
        Get CORS origins based on environment.
        
        Returns:
            List of allowed CORS origins
        """
        if self.is_production:
            return [self.frontend_url]
        return [
            self.frontend_url,
            "http://localhost:3000",
            "http://127.0.0.1:3000",
        ]


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance
    Uses LRU cache to avoid reloading settings on every call
    """
    return Settings()


# Global settings instance
settings = get_settings()

