"""Caching utilities."""

import hashlib
import json
from typing import Optional, Any
from cachetools import TTLCache
from app.config import settings
from app.logging_config import get_logger

logger = get_logger(__name__)


class ResponseCache:
    """Simple in-memory response cache."""

    def __init__(self, max_size: int = 1000, ttl: int = None):
        """
        Initialize cache.

        Args:
            max_size: Maximum cache size
            ttl: Time to live in seconds
        """
        self.cache = TTLCache(
            maxsize=max_size,
            ttl=ttl or settings.cache_ttl,
        )

    def _generate_key(self, *args, **kwargs) -> str:
        """
        Generate cache key from arguments.

        Args:
            *args: Positional arguments
            **kwargs: Keyword arguments

        Returns:
            Cache key string
        """
        key_data = json.dumps({"args": args, "kwargs": kwargs}, sort_keys=True)
        return hashlib.md5(key_data.encode()).hexdigest()

    def get(self, *args, **kwargs) -> Optional[Any]:
        """
        Get value from cache.

        Args:
            *args: Positional arguments for key generation
            **kwargs: Keyword arguments for key generation

        Returns:
            Cached value or None
        """
        if not settings.enable_caching:
            return None

        key = self._generate_key(*args, **kwargs)
        return self.cache.get(key)

    def set(self, value: Any, *args, **kwargs):
        """
        Set value in cache.

        Args:
            value: Value to cache
            *args: Positional arguments for key generation
            **kwargs: Keyword arguments for key generation
        """
        if not settings.enable_caching:
            return

        key = self._generate_key(*args, **kwargs)
        self.cache[key] = value
        logger.debug(f"Cached value with key: {key[:8]}...")


# Global cache instance
response_cache = ResponseCache()


