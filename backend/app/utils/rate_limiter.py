"""
Rate limiting utilities
Provides rate limiting functionality for API endpoints
"""
import time
from typing import Dict, Optional
from collections import defaultdict, deque
from datetime import datetime, timedelta

from app.core.logging_config import get_logger
from app.core.exceptions import RateLimitError

logger = get_logger(__name__)


class RateLimiter:
    """
    Efficient in-memory rate limiter with automatic cleanup.
    
    Uses deque for O(1) operations and memory-efficient storage.
    For production, use Redis for distributed rate limiting.
    """
    
    def __init__(self, max_requests: int, window_seconds: int):
        """
        Initialize rate limiter.
        
        Args:
            max_requests: Maximum requests allowed
            window_seconds: Time window in seconds
        """
        from collections import deque
        
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        # Use deque for efficient O(1) append/popleft operations
        self.requests: Dict[str, deque] = defaultdict(lambda: deque(maxlen=max_requests * 2))
        self._cleanup_interval = 300  # Cleanup every 5 minutes
        self._last_cleanup = time.time()
    
    def _cleanup_old_entries(self):
        """
        Remove old entries to prevent memory leaks.
        
        Uses efficient deque operations for better performance.
        """
        current_time = time.time()
        if current_time - self._last_cleanup < self._cleanup_interval:
            return

        cutoff_time = current_time - self.window_seconds
        keys_to_remove = []

        for key, timestamps_deque in self.requests.items():
            # Efficiently remove old timestamps from deque
            while timestamps_deque and timestamps_deque[0] <= cutoff_time:
                timestamps_deque.popleft()
            
            if not timestamps_deque:
                keys_to_remove.append(key)

        # Remove empty entries
        for key in keys_to_remove:
            del self.requests[key]

        self._last_cleanup = current_time
    
    def is_allowed(self, identifier: str) -> tuple[bool, Optional[int]]:
        """
        Check if request is allowed using efficient deque operations.
        
        Args:
            identifier: Unique identifier (user_id, IP, etc.)
        
        Returns:
            Tuple of (is_allowed, remaining_requests)
        """
        self._cleanup_old_entries()

        current_time = time.time()
        cutoff_time = current_time - self.window_seconds

        # Get deque for identifier
        timestamps_deque = self.requests[identifier]

        # Efficiently remove old timestamps
        while timestamps_deque and timestamps_deque[0] <= cutoff_time:
            timestamps_deque.popleft()

        # Check limit
        if len(timestamps_deque) >= self.max_requests:
            return False, 0

        # Add current request (O(1) operation)
        timestamps_deque.append(current_time)

        remaining = self.max_requests - len(timestamps_deque)
        return True, remaining
    
    def get_remaining(self, identifier: str) -> int:
        """
        Get remaining requests for identifier using efficient operations.
        
        Args:
            identifier: Unique identifier
        
        Returns:
            Number of remaining requests
        """
        self._cleanup_old_entries()

        current_time = time.time()
        cutoff_time = current_time - self.window_seconds

        timestamps_deque = self.requests[identifier]

        # Efficiently remove old timestamps
        while timestamps_deque and timestamps_deque[0] <= cutoff_time:
            timestamps_deque.popleft()

        return max(0, self.max_requests - len(timestamps_deque))
    
    def reset(self, identifier: str):
        """
        Reset rate limit for identifier
        
        Args:
            identifier: Unique identifier
        """
        if identifier in self.requests:
            del self.requests[identifier]


# Global rate limiters
_per_minute_limiter = RateLimiter(max_requests=60, window_seconds=60)
_per_hour_limiter = RateLimiter(max_requests=1000, window_seconds=3600)


def check_rate_limit(identifier: str, per_minute: bool = True) -> None:
    """
    Check rate limit and raise exception if exceeded
    
    Args:
        identifier: Unique identifier
        per_minute: Use per-minute or per-hour limit
    
    Raises:
        RateLimitError if limit exceeded
    """
    limiter = _per_minute_limiter if per_minute else _per_hour_limiter
    
    allowed, remaining = limiter.is_allowed(identifier)
    
    if not allowed:
        logger.warning("rate_limit_exceeded", identifier=identifier, per_minute=per_minute)
        raise RateLimitError(
            f"Rate limit exceeded. {'60 requests/minute' if per_minute else '1000 requests/hour'}"
        )
    
    logger.debug("rate_limit_check", identifier=identifier, remaining=remaining, per_minute=per_minute)

