"""
Sentry configuration for error tracking in production.
"""
import logging
from typing import Optional

from app.core.config import settings
from app.core.logging_config import get_logger

logger = get_logger(__name__)

sentry_sdk: Optional[object] = None


def init_sentry() -> None:
    """
    Initialize Sentry for error tracking.
    Only enabled in production if SENTRY_DSN is configured.
    """
    if not settings.enable_sentry or not settings.sentry_dsn:
        logger.info("sentry_disabled", reason="not_configured")
        return
    
    try:
        import sentry_sdk
        from sentry_sdk.integrations.fastapi import FastApiIntegration
        from sentry_sdk.integrations.logging import LoggingIntegration
        from sentry_sdk.integrations.sqlalchemy import SqlalchemyIntegration
        
        sentry_sdk.init(
            dsn=settings.sentry_dsn,
            environment=settings.environment,
            integrations=[
                FastApiIntegration(),
                LoggingIntegration(level=logging.INFO, event_level=logging.ERROR),
                SqlalchemyIntegration(),
            ],
            traces_sample_rate=0.1,  # 10% of transactions
            profiles_sample_rate=0.1,  # 10% of transactions
            send_default_pii=False,  # Don't send PII
            before_send=lambda event, hint: filter_sensitive_data(event),
        )
        
        logger.info("sentry_initialized", environment=settings.environment)
    except ImportError:
        logger.warning("sentry_not_installed", message="Install sentry-sdk for error tracking")
    except Exception as e:
        logger.error("sentry_init_failed", error=str(e))


def filter_sensitive_data(event: dict) -> dict:
    """
    Filter sensitive data from Sentry events.
    
    Args:
        event: Sentry event dictionary
    
    Returns:
        Filtered event
    """
    # Remove sensitive headers
    if "request" in event and "headers" in event["request"]:
        sensitive_headers = [
            "authorization",
            "cookie",
            "x-api-key",
            "x-auth-token",
        ]
        for header in sensitive_headers:
            event["request"]["headers"].pop(header, None)
    
    # Remove sensitive data from extra
    if "extra" in event:
        sensitive_keys = ["password", "secret", "token", "api_key"]
        for key in list(event["extra"].keys()):
            if any(sensitive in key.lower() for sensitive in sensitive_keys):
                event["extra"][key] = "[FILTERED]"
    
    return event

