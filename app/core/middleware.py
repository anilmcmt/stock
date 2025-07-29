"""
Custom middleware for the Indian Stocks Expert API
"""

import time
import logging
from typing import Callable, Dict, Optional
from collections import defaultdict
from datetime import datetime, timedelta
import asyncio

from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from .simple_config import settings
from .exceptions import RateLimitError

logger = logging.getLogger(__name__)

class LoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware for request/response logging and performance monitoring
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Start timing
        start_time = time.time()
        
        # Get client information
        client_ip = request.client.host if request.client else "unknown"
        user_agent = request.headers.get("user-agent", "unknown")
        
        # Log request
        logger.info(
            f"Request started: {request.method} {request.url.path}",
            extra={
                "method": request.method,
                "path": str(request.url.path),
                "query_params": dict(request.query_params),
                "client_ip": client_ip,
                "user_agent": user_agent
            }
        )
        
        try:
            # Process request
            response = await call_next(request)
            
            # Calculate processing time
            process_time = time.time() - start_time
            
            # Log response
            logger.info(
                f"Request completed: {request.method} {request.url.path} - {response.status_code}",
                extra={
                    "method": request.method,
                    "path": str(request.url.path),
                    "status_code": response.status_code,
                    "process_time": round(process_time, 3),
                    "client_ip": client_ip
                }
            )
            
            # Add performance headers
            response.headers["X-Process-Time"] = str(round(process_time, 3))
            response.headers["X-API-Version"] = settings.VERSION
            
            return response
            
        except Exception as e:
            # Calculate processing time
            process_time = time.time() - start_time
            
            # Log error
            logger.error(
                f"Request failed: {request.method} {request.url.path}",
                exc_info=True,
                extra={
                    "method": request.method,
                    "path": str(request.url.path),
                    "process_time": round(process_time, 3),
                    "client_ip": client_ip,
                    "error": str(e)
                }
            )
            
            # Re-raise the exception
            raise

class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Rate limiting middleware with different limits for different endpoints
    """
    
    def __init__(self, app):
        super().__init__(app)
        self.request_counts: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
        self.request_times: Dict[str, Dict[str, datetime]] = defaultdict(lambda: defaultdict(datetime))
        
        # Rate limits by endpoint pattern
        self.rate_limits = {
            "/api/v1/stocks": settings.RATE_LIMIT_PER_MINUTE,
            "/api/v1/technical": settings.RATE_LIMIT_PER_MINUTE,
            "/api/v1/news": settings.RATE_LIMIT_PER_MINUTE // 2,  # More expensive
            "/api/v1/chat": settings.RATE_LIMIT_PER_MINUTE // 4,  # AI calls are expensive
            "/api/v1/trading": settings.RATE_LIMIT_PER_MINUTE,
            "/api/v1/auto-trading": 10,  # Very limited for safety
            "/api/v1/portfolio": settings.RATE_LIMIT_PER_MINUTE,
            "/api/v1/risk": settings.RATE_LIMIT_PER_MINUTE // 2,
            "default": settings.RATE_LIMIT_PER_MINUTE
        }
        
        # Start cleanup task
        asyncio.create_task(self._cleanup_old_requests())
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        client_ip = request.client.host if request.client else "unknown"
        path = str(request.url.path)
        
        # Skip rate limiting for health checks and documentation
        if path in ["/health", "/docs", "/redoc", "/openapi.json", "/"]:
            return await call_next(request)
        
        # Determine rate limit for this endpoint
        rate_limit = self._get_rate_limit(path)
        
        # Check rate limit
        current_time = datetime.utcnow()
        minute_key = current_time.strftime("%Y-%m-%d %H:%M")
        
        # Clean old entries for this client
        self._clean_old_entries(client_ip, current_time)
        
        # Check current requests in this minute
        current_requests = self.request_counts[client_ip][minute_key]
        
        if current_requests >= rate_limit:
            logger.warning(
                f"Rate limit exceeded for {client_ip} on {path}",
                extra={
                    "client_ip": client_ip,
                    "path": path,
                    "requests": current_requests,
                    "limit": rate_limit
                }
            )
            
            return JSONResponse(
                status_code=429,
                content={
                    "error": {
                        "code": "RATE_LIMIT_EXCEEDED",
                        "message": f"Rate limit exceeded. Maximum {rate_limit} requests per minute allowed.",
                        "retry_after": 60 - current_time.second
                    }
                },
                headers={
                    "X-RateLimit-Limit": str(rate_limit),
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Reset": str(60 - current_time.second),
                    "Retry-After": str(60 - current_time.second)
                }
            )
        
        # Increment request count
        self.request_counts[client_ip][minute_key] += 1
        self.request_times[client_ip][minute_key] = current_time
        
        # Process request
        response = await call_next(request)
        
        # Add rate limit headers
        remaining = max(0, rate_limit - self.request_counts[client_ip][minute_key])
        response.headers["X-RateLimit-Limit"] = str(rate_limit)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        response.headers["X-RateLimit-Reset"] = str(60 - current_time.second)
        
        return response
    
    def _get_rate_limit(self, path: str) -> int:
        """Get rate limit for specific path"""
        for pattern, limit in self.rate_limits.items():
            if pattern in path:
                return limit
        return self.rate_limits["default"]
    
    def _clean_old_entries(self, client_ip: str, current_time: datetime):
        """Clean entries older than 1 minute"""
        cutoff_time = current_time - timedelta(minutes=1)
        
        keys_to_remove = []
        for minute_key, request_time in self.request_times[client_ip].items():
            if request_time <= cutoff_time:
                keys_to_remove.append(minute_key)
        
        for key in keys_to_remove:
            del self.request_counts[client_ip][key]
            del self.request_times[client_ip][key]
    
    async def _cleanup_old_requests(self):
        """Periodic cleanup of old request data"""
        while True:
            try:
                await asyncio.sleep(300)  # Clean every 5 minutes
                current_time = datetime.utcnow()
                cutoff_time = current_time - timedelta(minutes=5)
                
                # Clean old data
                clients_to_remove = []
                for client_ip in list(self.request_counts.keys()):
                    keys_to_remove = []
                    for minute_key, request_time in self.request_times[client_ip].items():
                        if request_time <= cutoff_time:
                            keys_to_remove.append(minute_key)
                    
                    for key in keys_to_remove:
                        if key in self.request_counts[client_ip]:
                            del self.request_counts[client_ip][key]
                        if key in self.request_times[client_ip]:
                            del self.request_times[client_ip][key]
                    
                    # Remove empty client entries
                    if not self.request_counts[client_ip]:
                        clients_to_remove.append(client_ip)
                
                for client_ip in clients_to_remove:
                    if client_ip in self.request_counts:
                        del self.request_counts[client_ip]
                    if client_ip in self.request_times:
                        del self.request_times[client_ip]
                
                logger.debug("Completed rate limit data cleanup")
                
            except Exception as e:
                logger.error(f"Error in rate limit cleanup: {e}")

class SecurityMiddleware(BaseHTTPMiddleware):
    """
    Security middleware for adding security headers
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)
        
        # Add security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        if settings.is_production:
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        
        return response

class CacheMiddleware(BaseHTTPMiddleware):
    """
    Simple cache middleware for GET requests
    """
    
    def __init__(self, app):
        super().__init__(app)
        self.cache: Dict[str, Dict] = {}
        
        # Cache TTL for different endpoints (in seconds)
        self.cache_ttl = {
            "/api/v1/stocks": 60,      # 1 minute for stock data
            "/api/v1/technical": 30,   # 30 seconds for technical data
            "/api/v1/news": 300,       # 5 minutes for news
            "/api/v1/portfolio": 60,   # 1 minute for portfolio
            "default": 30
        }
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Only cache GET requests
        if request.method != "GET":
            return await call_next(request)
        
        # Skip caching for certain endpoints
        path = str(request.url.path)
        if any(skip in path for skip in ["/docs", "/redoc", "/openapi.json", "/health"]):
            return await call_next(request)
        
        # Create cache key
        cache_key = f"{path}?{str(request.query_params)}"
        
        # Check cache
        if cache_key in self.cache:
            cache_entry = self.cache[cache_key]
            if datetime.utcnow() < cache_entry["expires"]:
                logger.debug(f"Cache hit for {cache_key}")
                
                # Create response from cache
                cached_response = Response(
                    content=cache_entry["content"],
                    status_code=cache_entry["status_code"],
                    headers=cache_entry["headers"]
                )
                cached_response.headers["X-Cache"] = "HIT"
                return cached_response
        
        # Process request
        response = await call_next(request)
        
        # Cache successful responses
        if response.status_code == 200:
            ttl = self._get_cache_ttl(path)
            
            # Read response content
            content = b""
            async for chunk in response.body_iterator:
                content += chunk
            
            # Store in cache
            self.cache[cache_key] = {
                "content": content,
                "status_code": response.status_code,
                "headers": dict(response.headers),
                "expires": datetime.utcnow() + timedelta(seconds=ttl)
            }
            
            # Create new response
            new_response = Response(
                content=content,
                status_code=response.status_code,
                headers=response.headers
            )
            new_response.headers["X-Cache"] = "MISS"
            new_response.headers["Cache-Control"] = f"max-age={ttl}"
            
            return new_response
        
        return response
    
    def _get_cache_ttl(self, path: str) -> int:
        """Get cache TTL for specific path"""
        for pattern, ttl in self.cache_ttl.items():
            if pattern in path:
                return ttl
        return self.cache_ttl["default"]