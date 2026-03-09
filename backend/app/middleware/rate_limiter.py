"""Rate limiting middleware (Redis-based sliding window) and request logging."""

import logging
import time
from typing import Optional

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

logger = logging.getLogger("pravya.middleware")


class RateLimiterMiddleware(BaseHTTPMiddleware):
    """Redis-based sliding window rate limiter."""

    def __init__(self, app, redis_client=None, auth_limit: int = 100, unauth_limit: int = 20):
        super().__init__(app)
        self.redis = redis_client
        self.auth_limit = auth_limit
        self.unauth_limit = unauth_limit

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        if not self.redis:
            return await call_next(request)

        # Skip rate limiting for health checks
        if request.url.path in ("/health", "/docs", "/openapi.json"):
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        auth_header = request.headers.get("authorization", "")
        is_authenticated = auth_header.startswith("Bearer ")

        limit = self.auth_limit if is_authenticated else self.unauth_limit
        key = f"rate_limit:{client_ip}:{'auth' if is_authenticated else 'unauth'}"

        try:
            current = await self.redis.incr(key)
            if current == 1:
                await self.redis.expire(key, 60)
            
            if current > limit:
                return JSONResponse(
                    status_code=429,
                    content={
                        "success": False,
                        "data": None,
                        "errors": [{"message": "Rate limit exceeded", "code": "RATE_LIMIT"}],
                    },
                    headers={"Retry-After": "60"},
                )
        except Exception:
            pass  # If Redis is down, don't block requests

        return await call_next(request)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Structured request/response logging."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        start_time = time.perf_counter()
        
        response = await call_next(request)
        
        duration_ms = (time.perf_counter() - start_time) * 1000
        
        logger.info(
            "request_completed",
            extra={
                "method": request.method,
                "path": str(request.url.path),
                "status_code": response.status_code,
                "duration_ms": round(duration_ms, 2),
                "client_ip": request.client.host if request.client else "unknown",
            },
        )
        
        response.headers["X-Response-Time"] = f"{duration_ms:.2f}ms"
        return response
