"""
Portfolio-related Pydantic schemas
"""

from typing import Optional, List
from pydantic import BaseModel, Field, validator
from datetime import datetime
from decimal import Decimal


class PortfolioBase(BaseModel):
    """Base portfolio schema"""

    name: str = Field(..., min_length=1, max_length=100, description="Portfolio name")
    description: Optional[str] = Field(None, max_length=500)
    initial_capital: Decimal = Field(..., gt=0, description="Initial capital")


class PortfolioCreate(PortfolioBase):
    """Schema for creating a portfolio"""

    pass


class PortfolioUpdate(BaseModel):
    """Schema for updating a portfolio"""

    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)


class PositionBase(BaseModel):
    """Base position schema"""

    symbol: str = Field(..., min_length=1, max_length=20)
    quantity: int = Field(..., gt=0, description="Number of shares")
    entry_price: Decimal = Field(..., gt=0, description="Entry price per share")

    @validator("symbol")
    def symbol_uppercase(cls, v):
        return v.upper().strip()


class PositionCreate(PositionBase):
    """Schema for creating a position"""

    stop_loss: Optional[Decimal] = Field(None, gt=0)
    target_price: Optional[Decimal] = Field(None, gt=0)


class PositionResponse(PositionBase):
    """Schema for position response"""

    id: int
    portfolio_id: int
    current_price: Optional[Decimal] = None
    current_value: Optional[Decimal] = None
    profit_loss: Optional[Decimal] = None
    profit_loss_percent: Optional[float] = None
    stop_loss: Optional[Decimal] = None
    target_price: Optional[Decimal] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PortfolioResponse(PortfolioBase):
    """Schema for portfolio response"""

    id: int
    user_id: int
    current_value: Decimal
    total_invested: Decimal
    total_profit_loss: Decimal
    total_profit_loss_percent: float
    positions: List[PositionResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PortfolioMetrics(BaseModel):
    """Portfolio performance metrics"""

    total_return: float
    annualized_return: float
    sharpe_ratio: float
    max_drawdown: float
    win_rate: float
    total_trades: int
    profitable_trades: int
