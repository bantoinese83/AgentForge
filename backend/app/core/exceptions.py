"""
Custom exception classes for the application
Provides structured error handling with proper HTTP status codes
"""
from typing import Optional, List, Dict, Any
from fastapi import HTTPException, status


class AgentForgeException(Exception):
    """Base exception for AgentForge"""
    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        details: Optional[List[Dict[str, Any]]] = None
    ):
        self.message = message
        self.status_code = status_code
        self.details = details or []
        super().__init__(self.message)


class ValidationError(AgentForgeException):
    """Validation error"""
    def __init__(self, message: str, details: Optional[List[Dict[str, Any]]] = None):
        super().__init__(
            message,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details=details
        )


class NotFoundError(AgentForgeException):
    """Resource not found error"""
    def __init__(self, resource: str, resource_id: Optional[str] = None):
        message = f"{resource} not found"
        if resource_id:
            message += f": {resource_id}"
        super().__init__(message, status_code=status.HTTP_404_NOT_FOUND)


class UnauthorizedError(AgentForgeException):
    """Unauthorized access error"""
    def __init__(self, message: str = "Unauthorized"):
        super().__init__(message, status_code=status.HTTP_401_UNAUTHORIZED)


class ForbiddenError(AgentForgeException):
    """Forbidden access error"""
    def __init__(self, message: str = "Forbidden"):
        super().__init__(message, status_code=status.HTTP_403_FORBIDDEN)


class RateLimitError(AgentForgeException):
    """Rate limit exceeded error"""
    def __init__(self, message: str = "Rate limit exceeded"):
        super().__init__(message, status_code=status.HTTP_429_TOO_MANY_REQUESTS)


class QuotaExceededError(AgentForgeException):
    """Usage quota exceeded error"""
    def __init__(self, message: str = "Usage quota exceeded"):
        super().__init__(message, status_code=status.HTTP_402_PAYMENT_REQUIRED)


class FileUploadError(AgentForgeException):
    """File upload error"""
    def __init__(self, message: str, details: Optional[List[Dict[str, Any]]] = None):
        super().__init__(
            message,
            status_code=status.HTTP_400_BAD_REQUEST,
            details=details
        )


class AnalysisError(AgentForgeException):
    """Analysis processing error"""
    def __init__(self, message: str, details: Optional[List[Dict[str, Any]]] = None):
        super().__init__(
            message,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            details=details
        )


class AgentGenerationError(AgentForgeException):
    """Agent generation error"""
    def __init__(self, message: str, details: Optional[List[Dict[str, Any]]] = None):
        super().__init__(
            message,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            details=details
        )


class DatabaseError(AgentForgeException):
    """Database operation error"""
    def __init__(self, message: str, details: Optional[List[Dict[str, Any]]] = None):
        super().__init__(
            message,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            details=details
        )


class ExternalServiceError(AgentForgeException):
    """External service error (OpenAI, Anthropic, etc.)"""
    def __init__(self, service: str, message: str, details: Optional[List[Dict[str, Any]]] = None):
        full_message = f"{service} error: {message}"
        super().__init__(
            full_message,
            status_code=status.HTTP_502_BAD_GATEWAY,
            details=details
        )


class StripeError(AgentForgeException):
    """Stripe payment error"""
    def __init__(self, message: str, details: Optional[List[Dict[str, Any]]] = None):
        super().__init__(
            message,
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            details=details
        )


class SecurityError(AgentForgeException):
    """Security-related error"""
    def __init__(self, message: str, details: Optional[List[Dict[str, Any]]] = None):
        super().__init__(
            message,
            status_code=status.HTTP_403_FORBIDDEN,
            details=details
        )


def handle_exception(exception: Exception) -> HTTPException:
    """
    Convert custom exceptions to FastAPI HTTPException
    
    Args:
        exception: The exception to handle
    
    Returns:
        HTTPException for FastAPI response
    """
    if isinstance(exception, AgentForgeException):
        return HTTPException(
            status_code=exception.status_code,
            detail={
                "error": exception.message,
                "details": exception.details
            }
        )
    
    # Default to 500 for unknown exceptions
    return HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail={
            "error": "Internal server error",
            "message": str(exception)
        }
    )

