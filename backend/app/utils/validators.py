"""
Validation utilities for data validation and sanitization
"""
import re
from typing import Any, Dict, List
from email.utils import parseaddr

from app.core.logging_config import get_logger
from app.core.exceptions import ValidationError

logger = get_logger(__name__)


def validate_email(email: str) -> bool:
    """
    Validate email address
    
    Args:
        email: Email to validate
    
    Returns:
        True if valid
    """
    if not email or not isinstance(email, str):
        return False
    
    # Basic email regex
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_team_name(name: str) -> bool:
    """
    Validate team name
    
    Args:
        name: Team name to validate
    
    Returns:
        True if valid
    """
    if not name or not isinstance(name, str):
        return False
    
    # Length check
    if len(name) < 1 or len(name) > 100:
        return False
    
    # No special characters except spaces, hyphens, underscores
    pattern = r'^[a-zA-Z0-9\s\-_]+$'
    return bool(re.match(pattern, name))


def validate_file_size(size: int, max_size: int) -> bool:
    """
    Validate file size
    
    Args:
        size: File size in bytes
        max_size: Maximum allowed size in bytes
    
    Returns:
        True if valid
    """
    return 0 < size <= max_size


def validate_file_type(filename: str, allowed_types: List[str]) -> bool:
    """
    Validate file type
    
    Args:
        filename: File name
        allowed_types: List of allowed extensions (with dot)
    
    Returns:
        True if valid
    """
    if not filename:
        return False
    
    ext = filename.lower().split('.')[-1]
    return f".{ext}" in allowed_types or ext in [t.lstrip('.') for t in allowed_types]


def sanitize_string(value: str, max_length: int = 1000) -> str:
    """
    Sanitize string input
    
    Args:
        value: String to sanitize
        max_length: Maximum length
    
    Returns:
        Sanitized string
    """
    if not isinstance(value, str):
        return ""
    
    # Remove null bytes
    value = value.replace('\x00', '')
    
    # Trim whitespace
    value = value.strip()
    
    # Limit length
    if len(value) > max_length:
        value = value[:max_length]
    
    return value


def validate_chat_content(content: str, min_length: int = 10) -> bool:
    """
    Validate chat log content
    
    Args:
        content: Chat content
        min_length: Minimum required length
    
    Returns:
        True if valid
    """
    if not content or not isinstance(content, str):
        return False
    
    # Check minimum length
    if len(content.strip()) < min_length:
        return False
    
    return True


def validate_agent_name(name: str) -> bool:
    """
    Validate agent name
    
    Args:
        name: Agent name
    
    Returns:
        True if valid
    """
    if not name or not isinstance(name, str):
        return False
    
    if len(name) < 1 or len(name) > 100:
        return False
    
    # Allow alphanumeric, spaces, hyphens, underscores
    pattern = r'^[a-zA-Z0-9\s\-_]+$'
    return bool(re.match(pattern, name))


def validate_url(url: str) -> bool:
    """
    Validate URL
    
    Args:
        url: URL to validate
    
    Returns:
        True if valid
    """
    if not url or not isinstance(url, str):
        return False
    
    pattern = r'^https?://[^\s/$.?#].[^\s]*$'
    return bool(re.match(pattern, url))


def validate_dict_structure(data: Dict[str, Any], required_keys: List[str]) -> bool:
    """
    Validate dictionary has required keys
    
    Args:
        data: Dictionary to validate
        required_keys: List of required keys
    
    Returns:
        True if valid
    """
    if not isinstance(data, dict):
        return False
    
    return all(key in data for key in required_keys)

