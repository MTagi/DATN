"""
Redis Caching Layer
Provides caching functionality for frequently accessed data.
"""
from __future__ import annotations

import os
import json
import logging
from typing import Any, Optional, Callable
from functools import wraps
import redis
from redis.exceptions import RedisError


logger = logging.getLogger(__name__)


class RedisCache:
    """
    Redis cache manager.
    Provides get, set, delete operations with automatic JSON serialization.
    """

    _instance: Optional[redis.Redis] = None

    @classmethod
    def get_instance(cls) -> Optional[redis.Redis]:
        """
        Get singleton Redis instance.
        Returns None if Redis is not available.
        """
        if cls._instance is None:
            redis_url = os.getenv("REDIS_URL")
            if redis_url:
                try:
                    cls._instance = redis.from_url(
                        redis_url,
                        decode_responses=True,
                        socket_connect_timeout=5,
                        socket_timeout=5,
                    )
                    # Test connection
                    cls._instance.ping()
                    logger.info("Redis cache connected successfully")
                except RedisError as e:
                    logger.warning(f"Redis not available: {e}. Continuing without cache.")
                    cls._instance = None
            else:
                logger.info("REDIS_URL not configured. Caching disabled.")

        return cls._instance

    @classmethod
    def is_available(cls) -> bool:
        """Check if Redis is available"""
        return cls.get_instance() is not None

    @classmethod
    def get(cls, key: str) -> Optional[Any]:
        """
        Get value from cache.

        Args:
            key: Cache key

        Returns:
            Cached value or None if not found/error
        """
        client = cls.get_instance()
        if not client:
            return None

        try:
            value = client.get(key)
            if value:
                return json.loads(value)
            return None
        except (RedisError, json.JSONDecodeError) as e:
            logger.error(f"Cache get error for key {key}: {e}")
            return None

    @classmethod
    def set(cls, key: str, value: Any, ttl: int = 300) -> bool:
        """
        Set value in cache.

        Args:
            key: Cache key
            value: Value to cache (will be JSON serialized)
            ttl: Time to live in seconds (default 5 minutes)

        Returns:
            bool: True if successful
        """
        client = cls.get_instance()
        if not client:
            return False

        try:
            serialized = json.dumps(value, default=str)
            client.setex(key, ttl, serialized)
            return True
        except (RedisError, TypeError) as e:
            logger.error(f"Cache set error for key {key}: {e}")
            return False

    @classmethod
    def delete(cls, key: str) -> bool:
        """
        Delete value from cache.

        Args:
            key: Cache key

        Returns:
            bool: True if successful
        """
        client = cls.get_instance()
        if not client:
            return False

        try:
            client.delete(key)
            return True
        except RedisError as e:
            logger.error(f"Cache delete error for key {key}: {e}")
            return False

    @classmethod
    def delete_pattern(cls, pattern: str) -> int:
        """
        Delete all keys matching pattern.

        Args:
            pattern: Pattern to match (e.g., "questions:*")

        Returns:
            int: Number of keys deleted
        """
        client = cls.get_instance()
        if not client:
            return 0

        try:
            keys = client.keys(pattern)
            if keys:
                return client.delete(*keys)
            return 0
        except RedisError as e:
            logger.error(f"Cache delete pattern error for pattern {pattern}: {e}")
            return 0

    @classmethod
    def clear_all(cls) -> bool:
        """
        Clear all cache entries.

        Returns:
            bool: True if successful
        """
        client = cls.get_instance()
        if not client:
            return False

        try:
            client.flushdb()
            return True
        except RedisError as e:
            logger.error(f"Cache clear error: {e}")
            return False


def cache_result(key_prefix: str, ttl: int = 300):
    """
    Decorator to cache function results.

    Args:
        key_prefix: Prefix for cache key
        ttl: Time to live in seconds

    Example:
        @cache_result("questions:search", ttl=600)
        def search_questions(query: str):
            # expensive operation
            return results
    """
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Build cache key from function arguments
            # Convert args/kwargs to a stable string representation
            args_key = ":".join(str(arg) for arg in args)
            kwargs_key = ":".join(f"{k}={v}" for k, v in sorted(kwargs.items()))
            cache_key = f"{key_prefix}:{args_key}:{kwargs_key}"

            # Try to get from cache
            if RedisCache.is_available():
                cached = RedisCache.get(cache_key)
                if cached is not None:
                    logger.debug(f"Cache hit: {cache_key}")
                    return cached

            # Execute function
            result = func(*args, **kwargs)

            # Cache result
            if RedisCache.is_available():
                RedisCache.set(cache_key, result, ttl)
                logger.debug(f"Cached result: {cache_key}")

            return result

        return wrapper
    return decorator


def invalidate_cache(pattern: str):
    """
    Invalidate cache entries matching pattern.

    Args:
        pattern: Pattern to match

    Example:
        # After updating a question
        invalidate_cache("questions:*")
    """
    if RedisCache.is_available():
        count = RedisCache.delete_pattern(pattern)
        logger.info(f"Invalidated {count} cache entries matching pattern: {pattern}")
