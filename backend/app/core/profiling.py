"""
Performance profiling utilities.
Provides tools for monitoring and analyzing code performance.
"""
import cProfile
import pstats
import time
from contextlib import contextmanager
from functools import wraps
from io import StringIO
from typing import Any, Callable, Generator, Optional, TypeVar

from app.core.logging_config import get_logger

logger = get_logger(__name__)

F = TypeVar('F', bound=Callable[..., Any])


@contextmanager
def profile_context(description: str = "Operation") -> Generator[None, None, None]:
    """
    Context manager for profiling code blocks.
    
    Args:
        description: Description of the operation being profiled
    
    Yields:
        None
    """
    profiler = cProfile.Profile()
    profiler.enable()
    start_time = time.time()
    
    try:
        yield
    finally:
        profiler.disable()
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Generate profile stats
        stream = StringIO()
        stats = pstats.Stats(profiler, stream=stream)
        stats.sort_stats('cumulative')
        stats.print_stats(20)  # Top 20 functions
        
        logger.info(
            "performance_profile",
            description=description,
            execution_time_seconds=execution_time,
            profile=stream.getvalue()
        )


def profile_function(func: F) -> F:
    """
    Decorator to profile function execution.
    
    Args:
        func: Function to profile
    
    Returns:
        Wrapped function with profiling
    """
    @wraps(func)
    async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
        with profile_context(f"{func.__name__} (async)"):
            return await func(*args, **kwargs)
    
    @wraps(func)
    def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
        with profile_context(f"{func.__name__} (sync)"):
            return func(*args, **kwargs)
    
    if hasattr(func, '__code__') and func.__code__.co_flags & 0x80:
        return async_wrapper  # type: ignore
    return sync_wrapper  # type: ignore


class PerformanceMonitor:
    """
    Performance monitoring utility.
    Tracks execution times and resource usage.
    """
    
    def __init__(self):
        self.metrics: Dict[str, list[float]] = {}
    
    def record(self, operation: str, duration: float) -> None:
        """
        Record operation duration.
        
        Args:
            operation: Operation name
            duration: Duration in seconds
        """
        if operation not in self.metrics:
            self.metrics[operation] = []
        self.metrics[operation].append(duration)
    
    def get_stats(self, operation: str) -> Dict[str, float]:
        """
        Get statistics for an operation.
        
        Args:
            operation: Operation name
        
        Returns:
            Statistics dictionary
        """
        if operation not in self.metrics or not self.metrics[operation]:
            return {}
        
        durations = self.metrics[operation]
        return {
            "count": len(durations),
            "total": sum(durations),
            "mean": sum(durations) / len(durations),
            "min": min(durations),
            "max": max(durations),
        }
    
    def get_all_stats(self) -> Dict[str, Dict[str, float]]:
        """
        Get statistics for all operations.
        
        Returns:
            Dictionary of operation statistics
        """
        return {op: self.get_stats(op) for op in self.metrics.keys()}
    
    def reset(self) -> None:
        """Reset all metrics."""
        self.metrics.clear()


# Global performance monitor
_performance_monitor = PerformanceMonitor()


def get_performance_monitor() -> PerformanceMonitor:
    """Get global performance monitor instance."""
    return _performance_monitor

