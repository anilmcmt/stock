"""
Trading-related Pydantic schemas
"""

from typing import Optional
from pydantic import BaseModel, Field, validator
from datetime import datetime
from decimal import Decimal
from enum import Enum


class OrderType(str, Enum):
    """Order types"""

    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP_LOSS = "STOP_LOSS"
    STOP_LOSS_LIMIT = "STOP_LOSS_LIMIT"


class OrderSide(str, Enum):
    """Order sides"""

    BUY = "BUY"
    SELL = "SELL"


class OrderStatus(str, Enum):
    """Order status"""

    PENDING = "PENDING"
    OPEN = "OPEN"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    FILLED = "FILLED"
    CANCELLED = "CANCELLED"
    REJECTED = "REJECTED"


class SignalType(str, Enum):
    """Trading signal types"""

    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"


class TradeSignal(BaseModel):
    """Trading signal schema"""

    symbol: str = Field(..., min_length=1, max_length=20)
    signal_type: SignalType
    confidence: int = Field(..., ge=0, le=100)
    entry_price: Decimal = Field(..., gt=0)
    target_price: Optional[Decimal] = Field(None, gt=0)
    stop_loss: Optional[Decimal] = Field(None, gt=0)
    reasoning: str
    risk_level: str = Field(..., description="LOW/MEDIUM/HIGH")
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    @validator("symbol")
    def symbol_uppercase(cls, v):
        return v.upper().strip()


class TradeOrder(BaseModel):
    """Trade order schema"""

    symbol: str = Field(..., min_length=1, max_length=20)
    order_type: OrderType
    order_side: OrderSide
    quantity: int = Field(..., gt=0)
    price: Optional[Decimal] = Field(None, gt=0, description="Required for LIMIT orders")
    stop_price: Optional[Decimal] = Field(None, gt=0, description="Required for STOP orders")

    @validator("symbol")
    def symbol_uppercase(cls, v):
        return v.upper().strip()

    @validator("price")
    def validate_price(cls, v, values):
        if values.get("order_type") in [OrderType.LIMIT, OrderType.STOP_LOSS_LIMIT] and v is None:
            raise ValueError("Price is required for LIMIT orders")
        return v


class TradeExecution(BaseModel):
    """Trade execution response"""

    order_id: str
    symbol: str
    order_type: OrderType
    order_side: OrderSide
    quantity: int
    executed_quantity: int
    price: Optional[Decimal]
    average_price: Optional[Decimal]
    status: OrderStatus
    message: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class AutoTradingConfig(BaseModel):
    """Auto trading configuration"""

    enabled: bool = False
    max_position_size: Decimal = Field(..., gt=0, description="Max position size in INR")
    max_daily_trades: int = Field(..., gt=0, le=100)
    risk_per_trade: float = Field(..., gt=0, le=0.1, description="Risk per trade (0-0.1)")
    min_confidence: int = Field(default=70, ge=0, le=100)
    use_stop_loss: bool = True
    use_take_profit: bool = True
    trading_hours_only: bool = True
    allowed_symbols: Optional[list[str]] = None

    @validator("allowed_symbols")
    def symbols_uppercase(cls, v):
        if v:
            return [symbol.upper().strip() for symbol in v]
        return v


class AutoTradingStatus(BaseModel):
    """Auto trading status"""

    enabled: bool
    total_trades_today: int
    successful_trades: int
    failed_trades: int
    total_profit_loss: Decimal
    active_positions: int
    last_trade_time: Optional[datetime]
