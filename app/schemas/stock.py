"""
Stock-related Pydantic schemas
"""

from typing import Optional, List
from pydantic import BaseModel, Field, validator
from datetime import datetime
from decimal import Decimal


class StockBase(BaseModel):
    """Base stock schema"""

    symbol: str = Field(..., min_length=1, max_length=20, description="Stock symbol (e.g., RELIANCE)")
    company_name: str = Field(..., min_length=1, max_length=200, description="Company name")
    exchange: str = Field(default="NSE", description="Exchange (NSE/BSE)")
    sector: Optional[str] = Field(None, max_length=100, description="Sector/Industry")

    @validator("symbol")
    def symbol_must_be_uppercase(cls, v):
        return v.upper().strip()

    @validator("exchange")
    def exchange_must_be_valid(cls, v):
        if v not in ["NSE", "BSE", "MCX"]:
            raise ValueError("Exchange must be NSE, BSE, or MCX")
        return v


class StockCreate(StockBase):
    """Schema for creating a stock"""

    current_price: Optional[Decimal] = Field(None, ge=0, description="Current price")
    previous_close: Optional[Decimal] = Field(None, ge=0, description="Previous close price")


class StockUpdate(BaseModel):
    """Schema for updating a stock"""

    company_name: Optional[str] = Field(None, min_length=1, max_length=200)
    sector: Optional[str] = Field(None, max_length=100)
    current_price: Optional[Decimal] = Field(None, ge=0)
    previous_close: Optional[Decimal] = Field(None, ge=0)
    day_change: Optional[Decimal] = None
    day_change_percent: Optional[float] = None
    volume: Optional[int] = Field(None, ge=0)
    market_cap: Optional[Decimal] = Field(None, ge=0)
    pe_ratio: Optional[float] = Field(None, ge=0)
    is_active: Optional[bool] = None


class StockResponse(StockBase):
    """Schema for stock response"""

    id: int
    current_price: Optional[Decimal] = None
    previous_close: Optional[Decimal] = None
    day_change: Optional[Decimal] = None
    day_change_percent: Optional[float] = None
    volume: Optional[int] = None
    market_cap: Optional[Decimal] = None
    pe_ratio: Optional[float] = None
    is_active: bool = True
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "symbol": "RELIANCE",
                "company_name": "Reliance Industries Ltd",
                "exchange": "NSE",
                "sector": "Energy",
                "current_price": 2500.00,
                "previous_close": 2480.00,
                "day_change": 20.00,
                "day_change_percent": 0.81,
                "volume": 1000000,
                "market_cap": 1500000000000,
                "pe_ratio": 12.5,
                "is_active": True,
                "created_at": "2024-01-01T00:00:00",
                "updated_at": "2024-01-01T00:00:00",
            }
        }


class StockListResponse(BaseModel):
    """Schema for stock list response"""

    stocks: List[StockResponse]
    total: int


class StockAnalysisRequest(BaseModel):
    """Schema for stock analysis request"""

    symbol: str = Field(..., min_length=1, max_length=20)
    analysis_type: str = Field(
        default="comprehensive",
        description="Type of analysis (technical/fundamental/comprehensive)",
    )
    timeframe: str = Field(
        default="1mo", description="Timeframe for analysis (1d/1wk/1mo/3mo/1y)"
    )

    @validator("symbol")
    def symbol_must_be_uppercase(cls, v):
        return v.upper().strip()

    @validator("analysis_type")
    def validate_analysis_type(cls, v):
        if v not in ["technical", "fundamental", "comprehensive"]:
            raise ValueError("Invalid analysis type")
        return v


class TechnicalIndicators(BaseModel):
    """Technical indicators schema"""

    rsi: Optional[float] = Field(None, ge=0, le=100, description="Relative Strength Index")
    macd: Optional[float] = Field(None, description="MACD value")
    macd_signal: Optional[float] = Field(None, description="MACD signal line")
    sma_20: Optional[float] = Field(None, ge=0, description="20-day SMA")
    sma_50: Optional[float] = Field(None, ge=0, description="50-day SMA")
    sma_200: Optional[float] = Field(None, ge=0, description="200-day SMA")
    bollinger_upper: Optional[float] = None
    bollinger_lower: Optional[float] = None
    volume_avg: Optional[int] = Field(None, ge=0)


class FundamentalData(BaseModel):
    """Fundamental data schema"""

    market_cap: Optional[Decimal] = None
    pe_ratio: Optional[float] = None
    pb_ratio: Optional[float] = None
    dividend_yield: Optional[float] = Field(None, ge=0, le=100)
    roe: Optional[float] = None
    debt_to_equity: Optional[float] = None
    profit_margin: Optional[float] = None
    revenue_growth: Optional[float] = None


class StockAnalysisResponse(BaseModel):
    """Schema for stock analysis response"""

    symbol: str
    analysis: str
    recommendation: str = Field(..., description="BUY/SELL/HOLD")
    confidence_score: int = Field(..., ge=0, le=100)
    target_price: Optional[Decimal] = None
    stop_loss: Optional[Decimal] = None
    expected_return: Optional[float] = None
    risk_level: str = Field(..., description="LOW/MEDIUM/HIGH")
    technical_indicators: Optional[TechnicalIndicators] = None
    fundamental_data: Optional[FundamentalData] = None
    risk_factors: List[str] = Field(default_factory=list)
    key_catalysts: List[str] = Field(default_factory=list)
    reasoning: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "symbol": "RELIANCE",
                "analysis": "Strong fundamentals with positive technical indicators",
                "recommendation": "BUY",
                "confidence_score": 85,
                "target_price": 2800.00,
                "stop_loss": 2400.00,
                "expected_return": 12.5,
                "risk_level": "MEDIUM",
                "risk_factors": ["Market volatility", "Oil price dependency"],
                "key_catalysts": ["Digital expansion", "Green energy transition"],
                "reasoning": "Based on DCF analysis and peer comparison",
                "timestamp": "2024-01-01T00:00:00",
            }
        }
