"""
Pydantic schemas for request/response validation
"""

from .base import ResponseModel, PaginatedResponse, ErrorResponse
from .stock import (
    StockBase,
    StockCreate,
    StockUpdate,
    StockResponse,
    StockListResponse,
    StockAnalysisRequest,
    StockAnalysisResponse,
)
from .user import (
    UserBase,
    UserCreate,
    UserUpdate,
    UserResponse,
    UserLogin,
    Token,
    TokenData,
)
from .portfolio import (
    PortfolioBase,
    PortfolioCreate,
    PortfolioResponse,
    PositionCreate,
    PositionResponse,
)
from .trading import (
    TradeSignal,
    TradeOrder,
    TradeExecution,
    AutoTradingConfig,
)

__all__ = [
    # Base
    "ResponseModel",
    "PaginatedResponse",
    "ErrorResponse",
    # Stock
    "StockBase",
    "StockCreate",
    "StockUpdate",
    "StockResponse",
    "StockListResponse",
    "StockAnalysisRequest",
    "StockAnalysisResponse",
    # User
    "UserBase",
    "UserCreate",
    "UserUpdate",
    "UserResponse",
    "UserLogin",
    "Token",
    "TokenData",
    # Portfolio
    "PortfolioBase",
    "PortfolioCreate",
    "PortfolioResponse",
    "PositionCreate",
    "PositionResponse",
    # Trading
    "TradeSignal",
    "TradeOrder",
    "TradeExecution",
    "AutoTradingConfig",
]
