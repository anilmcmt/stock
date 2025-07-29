"""
Pydantic models for stock-related operations
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class Exchange(str, Enum):
    NSE = "NSE"
    BSE = "BSE"

class RecommendationType(str, Enum):
    STRONG_BUY = "STRONG_BUY"
    BUY = "BUY"
    HOLD = "HOLD"
    SELL = "SELL"
    STRONG_SELL = "STRONG_SELL"

class RiskLevel(str, Enum):
    CONSERVATIVE = "conservative"
    MODERATE = "moderate"
    AGGRESSIVE = "aggressive"
    EXTREME_HIGH_RISK = "extreme_high_risk"

class TimeHorizon(str, Enum):
    ONE_WEEK = "1 Week"
    ONE_MONTH = "1 Month"
    THREE_MONTHS = "3 Months"
    SIX_MONTHS = "6 Months"

# Base Models
class StockBase(BaseModel):
    symbol: str = Field(..., description="Stock symbol (e.g., RELIANCE)")
    company_name: str = Field(..., description="Company name")
    exchange: Exchange = Field(..., description="Stock exchange")
    sector: Optional[str] = Field(None, description="Business sector")
    industry: Optional[str] = Field(None, description="Industry classification")

class StockCreate(StockBase):
    pass

class StockUpdate(BaseModel):
    company_name: Optional[str] = None
    sector: Optional[str] = None
    industry: Optional[str] = None
    current_price: Optional[float] = None
    market_cap: Optional[float] = None

class PriceData(BaseModel):
    open_price: float = Field(..., description="Opening price")
    high_price: float = Field(..., description="Highest price")
    low_price: float = Field(..., description="Lowest price")
    close_price: float = Field(..., description="Closing price")
    volume: int = Field(..., description="Trading volume")
    date: datetime = Field(..., description="Price date")

class TechnicalIndicators(BaseModel):
    rsi: Optional[float] = Field(None, description="Relative Strength Index")
    macd: Optional[float] = Field(None, description="MACD value")
    macd_signal: Optional[float] = Field(None, description="MACD signal line")
    bb_upper: Optional[float] = Field(None, description="Bollinger Band upper")
    bb_middle: Optional[float] = Field(None, description="Bollinger Band middle")
    bb_lower: Optional[float] = Field(None, description="Bollinger Band lower")
    support_level: Optional[float] = Field(None, description="Support level")
    resistance_level: Optional[float] = Field(None, description="Resistance level")

class FundamentalData(BaseModel):
    pe_ratio: Optional[float] = Field(None, description="Price to Earnings ratio")
    pb_ratio: Optional[float] = Field(None, description="Price to Book ratio")
    dividend_yield: Optional[float] = Field(None, description="Dividend yield %")
    eps: Optional[float] = Field(None, description="Earnings per share")
    book_value: Optional[float] = Field(None, description="Book value per share")
    market_cap: Optional[float] = Field(None, description="Market capitalization")

class StockInfo(StockBase):
    id: str
    current_price: Optional[float] = Field(None, description="Current market price")
    previous_close: Optional[float] = Field(None, description="Previous day close")
    day_change: Optional[float] = Field(None, description="Day price change")
    day_change_percent: Optional[float] = Field(None, description="Day change percentage")
    volume: Optional[int] = Field(None, description="Current volume")
    
    # Technical indicators
    technical: Optional[TechnicalIndicators] = None
    
    # Fundamental data
    fundamentals: Optional[FundamentalData] = None
    
    # Metadata
    last_updated: Optional[datetime] = None
    is_active: bool = True
    
    class Config:
        from_attributes = True

class StockAnalysisRequest(BaseModel):
    symbol: str = Field(..., description="Stock symbol to analyze")
    exchange: Optional[Exchange] = Field(Exchange.NSE, description="Stock exchange")
    analysis_type: Optional[str] = Field("comprehensive", description="Type of analysis")
    include_technical: bool = Field(True, description="Include technical analysis")
    include_fundamental: bool = Field(True, description="Include fundamental analysis")
    include_news: bool = Field(True, description="Include latest news impact")

class StockAnalysisResponse(BaseModel):
    stock_info: StockInfo
    ai_analysis: str = Field(..., description="AI-generated analysis")
    recommendation: RecommendationType = Field(..., description="AI recommendation")
    target_price: float = Field(..., description="Target price")
    stop_loss: Optional[float] = Field(None, description="Stop loss level")
    confidence_score: float = Field(..., ge=0, le=100, description="AI confidence (0-100)")
    upside_potential: float = Field(..., description="Upside potential percentage")
    risk_factors: List[str] = Field(default_factory=list, description="Identified risk factors")
    key_catalysts: List[str] = Field(default_factory=list, description="Key growth catalysts")
    
    class Config:
        from_attributes = True

class RecommendationRequest(BaseModel):
    investment_amount: float = Field(..., gt=0, description="Investment amount in INR")
    risk_level: RiskLevel = Field(..., description="Risk tolerance level")
    time_horizon: TimeHorizon = Field(..., description="Investment time horizon")
    sectors: Optional[List[str]] = Field(None, description="Preferred sectors")
    exclude_stocks: Optional[List[str]] = Field(None, description="Stocks to exclude")
    max_stocks: int = Field(5, ge=1, le=20, description="Maximum number of recommendations")

class StockRecommendation(BaseModel):
    stock_info: StockInfo
    recommendation: RecommendationType
    entry_price: float = Field(..., description="Recommended entry price")
    target_price: float = Field(..., description="Target price")
    stop_loss: Optional[float] = Field(None, description="Stop loss price")
    position_size: float = Field(..., description="Recommended position size in INR")
    ai_score: float = Field(..., ge=0, le=100, description="AI confidence score")
    analysis: str = Field(..., description="AI analysis and reasoning")
    upside_percent: float = Field(..., description="Expected upside percentage")
    risk_score: Optional[float] = Field(None, description="Risk score (0-100)")
    
    # Additional metrics for high-risk stocks
    volatility: Optional[float] = Field(None, description="30-day volatility")
    beta: Optional[float] = Field(None, description="Stock beta")
    momentum_score: Optional[float] = Field(None, description="Momentum score")

class RecommendationResponse(BaseModel):
    total_amount: float = Field(..., description="Total investment amount")
    risk_level: RiskLevel = Field(..., description="Selected risk level")
    recommendations: List[StockRecommendation] = Field(..., description="Stock recommendations")
    portfolio_allocation: Dict[str, float] = Field(..., description="Sector-wise allocation")
    risk_summary: str = Field(..., description="Portfolio risk summary")
    expected_return: float = Field(..., description="Expected portfolio return %")
    
    class Config:
        from_attributes = True

class TechnicalAnalysisRequest(BaseModel):
    symbol: str = Field(..., description="Stock symbol")
    exchange: Optional[Exchange] = Field(Exchange.NSE, description="Stock exchange")
    indicators: Optional[List[str]] = Field(None, description="Specific indicators to calculate")
    period: Optional[str] = Field("1y", description="Analysis period")

class TechnicalAnalysisResponse(BaseModel):
    symbol: str
    current_price: float
    technical_indicators: TechnicalIndicators
    signals: List[str] = Field(..., description="Trading signals")
    trend_analysis: str = Field(..., description="Trend analysis")
    support_resistance: Dict[str, float] = Field(..., description="Key levels")
    recommendation: str = Field(..., description="Technical recommendation")
    chart_data: Optional[Dict[str, Any]] = Field(None, description="Chart data for visualization")
    
    class Config:
        from_attributes = True

class PriceHistoryRequest(BaseModel):
    symbol: str = Field(..., description="Stock symbol")
    exchange: Optional[Exchange] = Field(Exchange.NSE)
    period: str = Field("1y", description="Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y)")
    interval: str = Field("1d", description="Data interval (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo)")

class PriceHistoryResponse(BaseModel):
    symbol: str
    period: str
    interval: str
    data: List[PriceData] = Field(..., description="Historical price data")
    summary: Dict[str, Any] = Field(..., description="Summary statistics")
    
    class Config:
        from_attributes = True

class MarketOverviewResponse(BaseModel):
    market_status: str = Field(..., description="Market status (OPEN/CLOSED)")
    indices: Dict[str, Dict[str, float]] = Field(..., description="Major indices data")
    top_gainers: List[StockInfo] = Field(..., description="Top gaining stocks")
    top_losers: List[StockInfo] = Field(..., description="Top losing stocks")
    most_active: List[StockInfo] = Field(..., description="Most active stocks by volume")
    market_sentiment: str = Field(..., description="Overall market sentiment")
    key_events: List[str] = Field(default_factory=list, description="Key market events")
    
    class Config:
        from_attributes = True

class SearchStocksRequest(BaseModel):
    query: str = Field(..., min_length=1, description="Search query")
    exchange: Optional[Exchange] = Field(None, description="Filter by exchange")
    sector: Optional[str] = Field(None, description="Filter by sector")
    limit: int = Field(10, ge=1, le=50, description="Maximum results")

class SearchStocksResponse(BaseModel):
    query: str
    results: List[StockInfo] = Field(..., description="Search results")
    total_found: int = Field(..., description="Total stocks found")
    
    class Config:
        from_attributes = True

class StockComparisonRequest(BaseModel):
    symbols: List[str] = Field(..., min_items=2, max_items=5, description="Stocks to compare")
    metrics: Optional[List[str]] = Field(None, description="Specific metrics to compare")

class StockComparisonResponse(BaseModel):
    symbols: List[str]
    comparison_data: Dict[str, Dict[str, Any]] = Field(..., description="Comparison metrics")
    ai_analysis: str = Field(..., description="AI comparison analysis")
    recommendation: str = Field(..., description="Which stock to choose")
    
    class Config:
        from_attributes = True

# Error response models
class ErrorResponse(BaseModel):
    error: Dict[str, Any] = Field(..., description="Error details")

class SuccessResponse(BaseModel):
    success: bool = Field(True, description="Operation success status")
    message: str = Field(..., description="Success message")
    data: Optional[Dict[str, Any]] = Field(None, description="Additional data")

# Validation functions
@validator('symbol', pre=True, always=True)
def validate_symbol(cls, v):
    if isinstance(v, str):
        return v.upper().strip()
    return v