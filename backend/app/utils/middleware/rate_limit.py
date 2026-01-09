"""
Rate Limiting Middleware
Provides API rate limiting to prevent abuse and DDoS attacks.
"""
from __future__ import annotations

import os
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware


def get_limiter() -> Limiter:
    """
    Create and configure rate limiter.
    Uses Redis for distributed rate limiting in production.
    Falls back to in-memory storage for development.
    """
    # Check if Redis is available
    redis_url = os.getenv("REDIS_URL")

    if redis_url:
        # Use Redis for distributed rate limiting (production)
        limiter = Limiter(
            key_func=get_remote_address,
            storage_uri=redis_url,
            default_limits=["200/hour", "50/minute"],  # Global default
            headers_enabled=True,
        )
    else:
        # Use in-memory storage (development)
        limiter = Limiter(
            key_func=get_remote_address,
            default_limits=["200/hour", "50/minute"],
            headers_enabled=True,
        )

    return limiter


# Create global limiter instance
limiter = get_limiter()


def setup_rate_limiting(app):
    """
    Setup rate limiting middleware for FastAPI app.

    Args:
        app: FastAPI application instance
    """
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
    app.add_middleware(SlowAPIMiddleware)


# Custom rate limit decorators for specific use cases
def ai_rate_limit():
    """Rate limit for AI endpoints (more restrictive)"""
    return limiter.limit("10/minute")


def auth_rate_limit():
    """Rate limit for authentication endpoints (prevent brute force)"""
    return limiter.limit("5/minute")


def expensive_rate_limit():
    """Rate limit for expensive operations"""
    return limiter.limit("30/hour")


def standard_rate_limit():
    """Standard rate limit for regular endpoints"""
    return limiter.limit("100/minute")
