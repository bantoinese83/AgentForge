"""
Decorators for common functionality.
Follows DRY principle by abstracting repeated logic.
"""
import time
from functools import wraps
from typing import Any, Callable, TypeVar

from app.core.logging_config import get_logger

logger = get_logger(__name__)

F = TypeVar('F', bound=Callable[..., Any])


def log_execution_time(func: F) -> F:
    """
    Decorator to log function execution time.
    
    Args:
        func: Function to decorate
    
    Returns:
        Wrapped function with timing
    """
    @wraps(func)
    async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
        start_time = time.time()
        try:
            result = await func(*args, **kwargs)
            execution_time = time.time() - start_time
            logger.info(
                "function_executed",
                function=func.__name__,
                execution_time_ms=round(execution_time * 1000, 2),
            )
            return result
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(
                "function_failed",
                function=func.__name__,
                execution_time_ms=round(execution_time * 1000, 2),
                error=str(e),
            )
            raise

    @wraps(func)
    def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            execution_time = time.time() - start_time
            logger.info(
                "function_executed",
                function=func.__name__,
                execution_time_ms=round(execution_time * 1000, 2),
            )
            return result
        except Exception as e:
            execution_time = time.time() - start_time
            logger.error(
                "function_failed",
                function=func.__name__,
                execution_time_ms=round(execution_time * 1000, 2),
                error=str(e),
            )
            raise

    # Return appropriate wrapper based on function type
    if hasattr(func, '__code__') and func.__code__.co_flags & 0x80:  # CO_COROUTINE
        return async_wrapper  # type: ignore
    return sync_wrapper  # type: ignore


def handle_errors(default_return: Any = None):
    """
    Decorator to handle errors gracefully with default return.
    
    Args:
        default_return: Value to return on error
    
    Returns:
        Decorator function
    """
    def decorator(func: F) -> F:
        @wraps(func)
        async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                logger.error(
                    "function_error",
                    function=func.__name__,
                    error=str(e),
                    exc_info=True,
                )
                return default_return

        @wraps(func)
        def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
            try:
                return func(*args, **kwargs)
            except Exception as e:
                logger.error(
                    "function_error",
                    function=func.__name__,
                    error=str(e),
                    exc_info=True,
                )
                return default_return

        if hasattr(func, '__code__') and func.__code__.co_flags & 0x80:
            return async_wrapper  # type: ignore
        return sync_wrapper  # type: ignore

    return decorator

