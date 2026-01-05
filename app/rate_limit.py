"""Rate limiting utilities."""

import time
from collections import defaultdict
from typing import Dict, Tuple
from app.config import settings
from app.exceptions import RateLimitError
from app.logging_config import get_logger

logger = get_logger(__name__)


class RateLimiter:
    """Simple in-memory rate limiter."""

    def __init__(self):
        """Initialize rate limiter."""
        self.requests_per_minute: Dict[str, list] = defaultdict(list)
        self.requests_per_hour: Dict[str, list] = defaultdict(list)

    def _clean_old_requests(self, request_times: list, window_seconds: int) -> None:
        """Remove requests outside the time window."""
        current_time = time.time()
        cutoff = current_time - window_seconds
        while request_times and request_times[0] < cutoff:
            request_times.pop(0)

    def check_rate_limit(self, identifier: str) -> Tuple[bool, Dict[str, int]]:
        """
        Check if request should be rate limited.

        Args:
            identifier: Unique identifier (e.g., IP address)

        Returns:
            Tuple of (allowed, rate_limit_info)
        """
        current_time = time.time()

        # Clean old requests
        self._clean_old_requests(
            self.requests_per_minute[identifier], 60
        )
        self._clean_old_requests(
            self.requests_per_hour[identifier], 3600
        )

        # Check limits
        minute_count = len(self.requests_per_minute[identifier])
        hour_count = len(self.requests_per_hour[identifier])

        allowed = (
            minute_count < settings.rate_limit_per_minute
            and hour_count < settings.rate_limit_per_hour
        )

        rate_limit_info = {
            "minute_limit": settings.rate_limit_per_minute,
            "minute_used": minute_count,
            "hour_limit": settings.rate_limit_per_hour,
            "hour_used": hour_count,
        }

        if allowed:
            # Record request
            self.requests_per_minute[identifier].append(current_time)
            self.requests_per_hour[identifier].append(current_time)

        return allowed, rate_limit_info

    def get_rate_limit_headers(self, identifier: str) -> Dict[str, str]:
        """
        Get rate limit headers for response.

        Args:
            identifier: Unique identifier

        Returns:
            Dictionary of rate limit headers
        """
        _, info = self.check_rate_limit(identifier)
        return {
            "X-RateLimit-Limit-Minute": str(info["minute_limit"]),
            "X-RateLimit-Remaining-Minute": str(
                max(0, info["minute_limit"] - info["minute_used"])
            ),
            "X-RateLimit-Limit-Hour": str(info["hour_limit"]),
            "X-RateLimit-Remaining-Hour": str(
                max(0, info["hour_limit"] - info["hour_used"])
            ),
        }


# Global rate limiter instance
rate_limiter = RateLimiter()


