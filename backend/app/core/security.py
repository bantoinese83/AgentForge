"""
Security utilities for production.
Includes input validation, sanitization, and security checks.
"""
import re
from typing import Optional
from urllib.parse import urlparse

from app.core.logging_config import get_logger
from app.core.exceptions import SecurityError

logger = get_logger(__name__)


def validate_url(url: str, allowed_domains: Optional[list[str]] = None) -> bool:
    """
    Validate URL and check against allowed domains.
    
    Args:
        url: URL to validate
        allowed_domains: List of allowed domains (None for any)
    
    Returns:
        True if valid and allowed
    
    Raises:
        SecurityError: If URL is invalid or not allowed
    """
    try:
        parsed = urlparse(url)
        
        # Check scheme
        if parsed.scheme not in ["http", "https"]:
            raise SecurityError(f"Invalid URL scheme: {parsed.scheme}")
        
        # Check domain if specified
        if allowed_domains:
            domain = parsed.netloc.lower()
            if not any(domain.endswith(allowed.lower()) for allowed in allowed_domains):
                raise SecurityError(f"Domain not allowed: {domain}")
        
        return True
    except Exception as e:
        logger.warning("url_validation_failed", url=url, error=str(e))
        raise SecurityError(f"Invalid URL: {str(e)}")


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to prevent path traversal and injection.
    
    Args:
        filename: Original filename
    
    Returns:
        Sanitized filename
    """
    # Remove path components
    filename = filename.replace("..", "").replace("/", "").replace("\\", "")
    
    # Remove dangerous characters
    filename = re.sub(r'[<>:"|?*]', "", filename)
    
    # Limit length
    if len(filename) > 255:
        filename = filename[:255]
    
    return filename


def validate_file_content(content: bytes, max_size: int) -> bool:
    """
    Validate file content for security.
    
    Args:
        content: File content bytes
        max_size: Maximum allowed size
    
    Returns:
        True if valid
    
    Raises:
        SecurityError: If file is invalid
    """
    if len(content) > max_size:
        raise SecurityError(f"File size {len(content)} exceeds maximum {max_size}")
    
    if len(content) == 0:
        raise SecurityError("File is empty")
    
    # Check for null bytes (potential security risk)
    if b"\x00" in content:
        raise SecurityError("File contains null bytes")
    
    return True


def check_rate_limit_abuse(identifier: str, requests_per_minute: int) -> bool:
    """
    Check for potential rate limit abuse.
    
    Args:
        identifier: Request identifier
        requests_per_minute: Current requests per minute
    
    Returns:
        True if potentially abusive
    """
    # Threshold for abuse detection (adjust based on your needs)
    abuse_threshold = requests_per_minute * 0.9  # 90% of limit
    
    if requests_per_minute >= abuse_threshold:
        logger.warning(
            "potential_rate_limit_abuse",
            identifier=identifier,
            requests_per_minute=requests_per_minute,
        )
        return True
    
    return False


def validate_secret_key(secret_key: str) -> bool:
    """
    Validate secret key strength.
    
    Args:
        secret_key: Secret key to validate
    
    Returns:
        True if valid
    
    Raises:
        SecurityError: If secret key is weak
    """
    if len(secret_key) < 32:
        raise SecurityError("Secret key must be at least 32 characters")
    
    # Check for common weak patterns
    weak_patterns = [
        "secret",
        "password",
        "12345",
        "admin",
        "test",
    ]
    
    secret_lower = secret_key.lower()
    if any(pattern in secret_lower for pattern in weak_patterns):
        raise SecurityError("Secret key contains weak patterns")
    
    return True

