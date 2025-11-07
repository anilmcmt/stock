"""
Prometheus metrics for monitoring
"""

from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from fastapi import Response
import time
from functools import wraps
import logging

logger = logging.getLogger(__name__)

# Request metrics
http_requests_total = Counter(
    'http_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status_code']
)

http_request_duration_seconds = Histogram(
    'http_request_duration_seconds',
    'HTTP request duration in seconds',
    ['method', 'endpoint']
)

http_requests_in_progress = Gauge(
    'http_requests_in_progress',
    'Number of HTTP requests in progress',
    ['method', 'endpoint']
)

# Database metrics
db_query_duration_seconds = Histogram(
    'db_query_duration_seconds',
    'Database query duration in seconds',
    ['query_type']
)

db_connections_active = Gauge(
    'db_connections_active',
    'Number of active database connections'
)

# Business metrics
stocks_analyzed_total = Counter(
    'stocks_analyzed_total',
    'Total number of stocks analyzed',
    ['analysis_type']
)

trades_executed_total = Counter(
    'trades_executed_total',
    'Total number of trades executed',
    ['order_type', 'order_side', 'status']
)

portfolio_value_total = Gauge(
    'portfolio_value_total',
    'Total portfolio value',
    ['user_id', 'portfolio_id']
)

ai_requests_total = Counter(
    'ai_requests_total',
    'Total AI/LLM requests',
    ['service', 'status']
)

ai_request_duration_seconds = Histogram(
    'ai_request_duration_seconds',
    'AI/LLM request duration in seconds',
    ['service']
)

# Cache metrics
cache_hits_total = Counter(
    'cache_hits_total',
    'Total cache hits',
    ['cache_type']
)

cache_misses_total = Counter(
    'cache_misses_total',
    'Total cache misses',
    ['cache_type']
)

# External API metrics
external_api_requests_total = Counter(
    'external_api_requests_total',
    'Total external API requests',
    ['service', 'status']
)

external_api_duration_seconds = Histogram(
    'external_api_duration_seconds',
    'External API request duration',
    ['service']
)

# Error metrics
errors_total = Counter(
    'errors_total',
    'Total number of errors',
    ['error_type', 'endpoint']
)


def track_request(method: str, endpoint: str, status_code: int):
    """Track HTTP request metrics"""
    http_requests_total.labels(
        method=method,
        endpoint=endpoint,
        status_code=status_code
    ).inc()


def track_request_duration(method: str, endpoint: str, duration: float):
    """Track HTTP request duration"""
    http_request_duration_seconds.labels(
        method=method,
        endpoint=endpoint
    ).observe(duration)


def track_db_query(query_type: str, duration: float):
    """Track database query metrics"""
    db_query_duration_seconds.labels(query_type=query_type).observe(duration)


def track_stock_analysis(analysis_type: str):
    """Track stock analysis metrics"""
    stocks_analyzed_total.labels(analysis_type=analysis_type).inc()


def track_trade_execution(order_type: str, order_side: str, status: str):
    """Track trade execution metrics"""
    trades_executed_total.labels(
        order_type=order_type,
        order_side=order_side,
        status=status
    ).inc()


def track_ai_request(service: str, status: str, duration: float):
    """Track AI request metrics"""
    ai_requests_total.labels(service=service, status=status).inc()
    ai_request_duration_seconds.labels(service=service).observe(duration)


def track_cache(cache_type: str, hit: bool):
    """Track cache metrics"""
    if hit:
        cache_hits_total.labels(cache_type=cache_type).inc()
    else:
        cache_misses_total.labels(cache_type=cache_type).inc()


def track_external_api(service: str, status: str, duration: float):
    """Track external API metrics"""
    external_api_requests_total.labels(service=service, status=status).inc()
    external_api_duration_seconds.labels(service=service).observe(duration)


def track_error(error_type: str, endpoint: str):
    """Track error metrics"""
    errors_total.labels(error_type=error_type, endpoint=endpoint).inc()


def measure_time(metric: Histogram):
    """Decorator to measure execution time"""
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = await func(*args, **kwargs)
                return result
            finally:
                duration = time.time() - start_time
                metric.observe(duration)

        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                return result
            finally:
                duration = time.time() - start_time
                metric.observe(duration)

        # Return appropriate wrapper based on function type
        import asyncio
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper

    return decorator


async def metrics_endpoint() -> Response:
    """Endpoint to expose Prometheus metrics"""
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )
