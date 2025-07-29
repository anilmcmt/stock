"""
Custom exceptions and error handling for the Indian Stocks Expert API
"""

from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from typing import Any, Dict, Optional
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class CustomException(Exception):
    """
    Base custom exception class
    """
    
    def __init__(
        self,
        message: str,
        status_code: int = 500,
        error_code: str = "INTERNAL_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.details = details or {}
        super().__init__(message)

class ValidationError(CustomException):
    """Validation error exception"""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            status_code=422,
            error_code="VALIDATION_ERROR",
            details=details
        )

class NotFoundError(CustomException):
    """Resource not found exception"""
    
    def __init__(self, resource: str, identifier: str = ""):
        message = f"{resource} not found"
        if identifier:
            message += f": {identifier}"
        
        super().__init__(
            message=message,
            status_code=404,
            error_code="NOT_FOUND",
            details={"resource": resource, "identifier": identifier}
        )

class AuthenticationError(CustomException):
    """Authentication error exception"""
    
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(
            message=message,
            status_code=401,
            error_code="AUTHENTICATION_ERROR"
        )

class AuthorizationError(CustomException):
    """Authorization error exception"""
    
    def __init__(self, message: str = "Insufficient permissions"):
        super().__init__(
            message=message,
            status_code=403,
            error_code="AUTHORIZATION_ERROR"
        )

class RateLimitError(CustomException):
    """Rate limit exceeded exception"""
    
    def __init__(self, message: str = "Rate limit exceeded"):
        super().__init__(
            message=message,
            status_code=429,
            error_code="RATE_LIMIT_EXCEEDED"
        )

class ExternalAPIError(CustomException):
    """External API error exception"""
    
    def __init__(self, service: str, message: str, status_code: int = 503):
        super().__init__(
            message=f"{service} API error: {message}",
            status_code=status_code,
            error_code="EXTERNAL_API_ERROR",
            details={"service": service, "original_message": message}
        )

class DatabaseError(CustomException):
    """Database operation error exception"""
    
    def __init__(self, operation: str, message: str):
        super().__init__(
            message=f"Database {operation} error: {message}",
            status_code=500,
            error_code="DATABASE_ERROR",
            details={"operation": operation, "original_message": message}
        )

class BusinessLogicError(CustomException):
    """Business logic error exception"""
    
    def __init__(self, message: str, error_code: str = "BUSINESS_LOGIC_ERROR"):
        super().__init__(
            message=message,
            status_code=400,
            error_code=error_code
        )

class TradingError(CustomException):
    """Trading operation error exception"""
    
    def __init__(self, message: str, trade_details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=f"Trading error: {message}",
            status_code=400,
            error_code="TRADING_ERROR",
            details=trade_details or {}
        )

class MarketDataError(CustomException):
    """Market data error exception"""
    
    def __init__(self, symbol: str, message: str):
        super().__init__(
            message=f"Market data error for {symbol}: {message}",
            status_code=503,
            error_code="MARKET_DATA_ERROR",
            details={"symbol": symbol, "original_message": message}
        )

class PortfolioError(CustomException):
    """Portfolio operation error exception"""
    
    def __init__(self, message: str, portfolio_id: Optional[str] = None):
        super().__init__(
            message=f"Portfolio error: {message}",
            status_code=400,
            error_code="PORTFOLIO_ERROR",
            details={"portfolio_id": portfolio_id} if portfolio_id else {}
        )

async def custom_exception_handler(request: Request, exc: CustomException) -> JSONResponse:
    """
    Custom exception handler for all CustomException types
    """
    
    # Log the error
    logger.error(
        f"Custom exception: {exc.error_code} - {exc.message}",
        extra={
            "error_code": exc.error_code,
            "status_code": exc.status_code,
            "details": exc.details,
            "path": str(request.url.path),
            "method": request.method,
            "client": request.client.host if request.client else "unknown"
        }
    )
    
    # Prepare error response
    error_response = {
        "error": {
            "code": exc.error_code,
            "message": exc.message,
            "timestamp": datetime.utcnow().isoformat(),
            "path": str(request.url.path),
            "method": request.method
        }
    }
    
    # Add details in development mode
    from .simple_config import settings
    if not settings.is_production and exc.details:
        error_response["error"]["details"] = exc.details
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response
    )

async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """
    Custom handler for FastAPI HTTPExceptions
    """
    
    # Log the error
    logger.warning(
        f"HTTP exception: {exc.status_code} - {exc.detail}",
        extra={
            "status_code": exc.status_code,
            "path": str(request.url.path),
            "method": request.method,
            "client": request.client.host if request.client else "unknown"
        }
    )
    
    # Prepare error response
    error_response = {
        "error": {
            "code": f"HTTP_{exc.status_code}",
            "message": exc.detail,
            "timestamp": datetime.utcnow().isoformat(),
            "path": str(request.url.path),
            "method": request.method
        }
    }
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response
    )

async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Handler for unexpected exceptions
    """
    
    # Log the error
    logger.error(
        f"Unexpected exception: {type(exc).__name__} - {str(exc)}",
        exc_info=True,
        extra={
            "path": str(request.url.path),
            "method": request.method,
            "client": request.client.host if request.client else "unknown"
        }
    )
    
    # Prepare error response
    from .simple_config import settings
    error_response = {
        "error": {
            "code": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected error occurred",
            "timestamp": datetime.utcnow().isoformat(),
            "path": str(request.url.path),
            "method": request.method
        }
    }
    
    # Add exception details in development mode
    if not settings.is_production:
        error_response["error"]["details"] = {
            "exception_type": type(exc).__name__,
            "exception_message": str(exc)
        }
    
    return JSONResponse(
        status_code=500,
        content=error_response
    )