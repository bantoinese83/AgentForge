"""
Caching utilities for performance optimization.
Implements in-memory caching with TTL and LRU eviction.
"""
import time
from functools import wraps
from typing import Any, Callable, Dict, Optional, TypeVar
from collections import OrderedDict

from app.core.logging_config import get_logger

logger = get_logger(__name__)

F = TypeVar('F', bound=Callable[..., Any])


class LRUCache:
    """
    LRU (Least Recently Used) cache with TTL support.
    Efficient memory management with automatic eviction.
    """
    
    def __init__(self, max_size: int = 128, ttl_seconds: Optional[int] = None):
        """
        Initialize LRU cache.
        
        Args:
            max_size: Maximum number of items to cache
            ttl_seconds: Time-to-live in seconds (None for no expiration)
        """
        self.max_size = max_size
        self.ttl_seconds = ttl_seconds
        self.cache: OrderedDict[str, tuple[Any, float]] = OrderedDict()
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.
        
        Args:
            key: Cache key
        
        Returns:
            Cached value or None if not found/expired
        """
        if key not in self.cache:
            return None
        
        value, timestamp = self.cache[key]
        
        # Check TTL
        if self.ttl_seconds and (time.time() - timestamp) > self.ttl_seconds:
            del self.cache[key]
            return None
        
        # Move to end (most recently used)
        self.cache.move_to_end(key)
        return value
    
    def set(self, key: str, value: Any) -> None:
        """
        Set value in cache.
        
        Args:
            key: Cache key
            value: Value to cache
        """
        if key in self.cache:
            # Update existing
            self.cache.move_to_end(key)
        elif len(self.cache) >= self.max_size:
            # Evict least recently used
            self.cache.popitem(last=False)
        
        self.cache[key] = (value, time.time())
    
    def clear(self) -> None:
        """Clear all cache entries."""
        self.cache.clear()
    
    def size(self) -> int:
        """Get current cache size."""
        return len(self.cache)


# Global caches for different use cases
_chat_log_cache: LRUCache = LRUCache(max_size=64, ttl_seconds=300)  # 5 minutes
_analysis_cache: LRUCache = LRUCache(max_size=32, ttl_seconds=600)  # 10 minutes
_insights_cache: LRUCache = LRUCache(max_size=128, ttl_seconds=1800)  # 30 minutes


def cached(ttl_seconds: Optional[int] = None, cache_instance: Optional[LRUCache] = None):
    """
    Decorator for caching function results.
    
    Args:
        ttl_seconds: Time-to-live in seconds
        cache_instance: Custom cache instance (uses default if None)
    
    Returns:
        Decorator function
    """
    cache = cache_instance or LRUCache(max_size=128, ttl_seconds=ttl_seconds)
    
    def decorator(func: F) -> F:
        @wraps(func)
        async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
            # Create cache key from function name and arguments
            cache_key = f"{func.__name__}:{hash((args, tuple(sorted(kwargs.items()))))}"
            
            # Check cache
            cached_value = cache.get(cache_key)
            if cached_value is not None:
                logger.debug("cache_hit", function=func.__name__, key=cache_key)
                return cached_value
            
            # Execute function
            result = await func(*args, **kwargs)
            
            # Store in cache
            cache.set(cache_key, result)
            logger.debug("cache_miss", function=func.__name__, key=cache_key)
            
            return result
        
        @wraps(func)
        def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
            # Create cache key from function name and arguments
            cache_key = f"{func.__name__}:{hash((args, tuple(sorted(kwargs.items()))))}"
            
            # Check cache
            cached_value = cache.get(cache_key)
            if cached_value is not None:
                logger.debug("cache_hit", function=func.__name__, key=cache_key)
                return cached_value
            
            # Execute function
            result = func(*args, **kwargs)
            
            # Store in cache
            cache.set(cache_key, result)
            logger.debug("cache_miss", function=func.__name__, key=cache_key)
            
            return result
        
        # Return appropriate wrapper
        if hasattr(func, '__code__') and func.__code__.co_flags & 0x80:
            return async_wrapper  # type: ignore
        return sync_wrapper  # type: ignore
    
    return decorator


def get_chat_log_cache() -> LRUCache:
    """Get chat log cache instance."""
    return _chat_log_cache


def get_analysis_cache() -> LRUCache:
    """Get analysis cache instance."""
    return _analysis_cache


def get_insights_cache() -> LRUCache:
    """Get insights cache instance."""
    return _insights_cache

