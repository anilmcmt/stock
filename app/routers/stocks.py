"""
Stock analysis endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
import asyncio
from datetime import datetime, timedelta
import random

from ..database.database import get_db
from ..models.stock_models import (
    StockAnalysisRequest, StockAnalysisResponse,
    RecommendationRequest, RecommendationResponse,
    StockInfo, SearchStocksRequest, SearchStocksResponse,
    MarketOverviewResponse, StockComparisonRequest, StockComparisonResponse,
    PriceHistoryRequest, PriceHistoryResponse
)
from ..services.stock_service import StockService
from ..services.ai_service import AIService
from ..core.exceptions import NotFoundError, ValidationError
from ..core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter()

@router.get("/overview", response_model=MarketOverviewResponse)
async def get_market_overview(
    db: AsyncSession = Depends(get_db)
):
    """
    Get comprehensive market overview with top gainers, losers, and active stocks
    """
    try:
        stock_service = StockService(db)
        overview = await stock_service.get_market_overview()
        return overview
    
    except Exception as e:
        logger.error(f"Error getting market overview: {e}")
        raise HTTPException(status_code=500, detail="Failed to get market overview")

@router.get("/search", response_model=SearchStocksResponse)
async def search_stocks(
    query: str = Query(..., min_length=1, description="Search query"),
    exchange: Optional[str] = Query(None, description="Filter by exchange (NSE/BSE)"),
    sector: Optional[str] = Query(None, description="Filter by sector"),
    limit: int = Query(10, ge=1, le=50, description="Maximum results"),
    db: AsyncSession = Depends(get_db)
):
    """
    Search stocks by symbol, company name, or sector
    """
    try:
        stock_service = StockService(db)
        
        search_request = SearchStocksRequest(
            query=query,
            exchange=exchange,
            sector=sector,
            limit=limit
        )
        
        results = await stock_service.search_stocks(search_request)
        return results
    
    except Exception as e:
        logger.error(f"Error searching stocks: {e}")
        raise HTTPException(status_code=500, detail="Failed to search stocks")

@router.get("/{symbol}", response_model=StockInfo)
async def get_stock_info(
    symbol: str,
    exchange: str = Query("NSE", description="Stock exchange"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get detailed information about a specific stock
    """
    try:
        stock_service = StockService(db)
        stock_info = await stock_service.get_stock_info(symbol, exchange)
        
        if not stock_info:
            raise NotFoundError("Stock", f"{symbol} on {exchange}")
        
        return stock_info
    
    except NotFoundError:
        raise
    except Exception as e:
        logger.error(f"Error getting stock info for {symbol}: {e}")
        raise HTTPException(status_code=500, detail="Failed to get stock information")

@router.post("/{symbol}/analyze", response_model=StockAnalysisResponse)
async def analyze_stock(
    symbol: str,
    request: StockAnalysisRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """
    Get comprehensive AI-powered stock analysis
    """
    try:
        stock_service = StockService(db)
        ai_service = AIService()
        
        # Update request with symbol if not provided
        if not request.symbol:
            request.symbol = symbol
        
        # Get stock analysis
        analysis = await stock_service.analyze_stock(request, ai_service)
        
        # Background task to update stock data
        background_tasks.add_task(
            stock_service.update_stock_data_background,
            symbol,
            request.exchange or "NSE"
        )
        
        return analysis
    
    except ValidationError:
        raise
    except Exception as e:
        logger.error(f"Error analyzing stock {symbol}: {e}")
        raise HTTPException(status_code=500, detail="Failed to analyze stock")

@router.post("/recommendations", response_model=RecommendationResponse)
async def get_recommendations(
    request: RecommendationRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """
    Get AI-powered stock recommendations based on investment criteria
    """
    try:
        stock_service = StockService(db)
        ai_service = AIService()
        
        # Generate recommendations
        recommendations = await stock_service.get_recommendations(request, ai_service)
        
        # Background task to save recommendations to user's history
        background_tasks.add_task(
            stock_service.save_recommendations_background,
            recommendations
        )
        
        return recommendations
    
    except ValidationError:
        raise
    except Exception as e:
        logger.error(f"Error generating recommendations: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate recommendations")

@router.post("/compare", response_model=StockComparisonResponse)
async def compare_stocks(
    request: StockComparisonRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Compare multiple stocks side by side
    """
    try:
        stock_service = StockService(db)
        ai_service = AIService()
        
        comparison = await stock_service.compare_stocks(request, ai_service)
        return comparison
    
    except ValidationError:
        raise
    except Exception as e:
        logger.error(f"Error comparing stocks: {e}")
        raise HTTPException(status_code=500, detail="Failed to compare stocks")

@router.get("/{symbol}/history", response_model=PriceHistoryResponse)
async def get_price_history(
    symbol: str,
    period: str = Query("1y", description="Time period"),
    interval: str = Query("1d", description="Data interval"),
    exchange: str = Query("NSE", description="Stock exchange"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get historical price data for a stock
    """
    try:
        stock_service = StockService(db)
        
        request = PriceHistoryRequest(
            symbol=symbol,
            exchange=exchange,
            period=period,
            interval=interval
        )
        
        history = await stock_service.get_price_history(request)
        return history
    
    except ValidationError:
        raise
    except Exception as e:
        logger.error(f"Error getting price history for {symbol}: {e}")
        raise HTTPException(status_code=500, detail="Failed to get price history")

@router.get("/sectors/overview")
async def get_sectors_overview(
    db: AsyncSession = Depends(get_db)
):
    """
    Get sector-wise market overview
    """
    try:
        stock_service = StockService(db)
        sectors = await stock_service.get_sectors_overview()
        return sectors
    
    except Exception as e:
        logger.error(f"Error getting sectors overview: {e}")
        raise HTTPException(status_code=500, detail="Failed to get sectors overview")

@router.get("/top/{category}")
async def get_top_stocks(
    category: str,
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db)
):
    """
    Get top stocks by category (gainers, losers, volume, etc.)
    """
    try:
        stock_service = StockService(db)
        
        valid_categories = ["gainers", "losers", "volume", "value", "market_cap"]
        if category not in valid_categories:
            raise ValidationError(f"Invalid category. Must be one of: {valid_categories}")
        
        stocks = await stock_service.get_top_stocks(category, limit)
        return {"category": category, "stocks": stocks}
    
    except ValidationError:
        raise
    except Exception as e:
        logger.error(f"Error getting top {category} stocks: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get top {category} stocks")

@router.post("/{symbol}/watchlist")
async def add_to_watchlist(
    symbol: str,
    exchange: str = Query("NSE"),
    db: AsyncSession = Depends(get_db)
):
    """
    Add stock to user's watchlist (requires authentication in production)
    """
    try:
        stock_service = StockService(db)
        
        # In production, get user_id from authentication
        user_id = "default_user"  # Placeholder
        
        result = await stock_service.add_to_watchlist(user_id, symbol, exchange)
        return {"success": True, "message": f"Added {symbol} to watchlist"}
    
    except Exception as e:
        logger.error(f"Error adding {symbol} to watchlist: {e}")
        raise HTTPException(status_code=500, detail="Failed to add to watchlist")

@router.delete("/{symbol}/watchlist")
async def remove_from_watchlist(
    symbol: str,
    exchange: str = Query("NSE"),
    db: AsyncSession = Depends(get_db)
):
    """
    Remove stock from user's watchlist
    """
    try:
        stock_service = StockService(db)
        
        # In production, get user_id from authentication
        user_id = "default_user"  # Placeholder
        
        result = await stock_service.remove_from_watchlist(user_id, symbol, exchange)
        return {"success": True, "message": f"Removed {symbol} from watchlist"}
    
    except Exception as e:
        logger.error(f"Error removing {symbol} from watchlist: {e}")
        raise HTTPException(status_code=500, detail="Failed to remove from watchlist")

@router.get("/watchlist/user")
async def get_user_watchlist(
    db: AsyncSession = Depends(get_db)
):
    """
    Get user's watchlist with current prices
    """
    try:
        stock_service = StockService(db)
        
        # In production, get user_id from authentication
        user_id = "default_user"  # Placeholder
        
        watchlist = await stock_service.get_user_watchlist(user_id)
        return {"watchlist": watchlist}
    
    except Exception as e:
        logger.error(f"Error getting user watchlist: {e}")
        raise HTTPException(status_code=500, detail="Failed to get watchlist")

@router.post("/bulk-update")
async def bulk_update_stocks(
    background_tasks: BackgroundTasks,
    symbols: Optional[List[str]] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Trigger bulk update of stock data (admin endpoint)
    """
    try:
        stock_service = StockService(db)
        
        # Run bulk update in background
        background_tasks.add_task(
            stock_service.bulk_update_stocks,
            symbols
        )
        
        return {
            "success": True,
            "message": f"Bulk update started for {len(symbols) if symbols else 'all'} stocks"
        }
    
    except Exception as e:
        logger.error(f"Error starting bulk update: {e}")
        raise HTTPException(status_code=500, detail="Failed to start bulk update")

@router.get("/{symbol}/historical")
async def get_stock_historical(
    symbol: str,
    period: str = Query("1M", description="Time period: 1D, 1W, 1M, 3M, 6M, 1Y"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get historical price data for a stock (for chart display)
    """
    try:
        # Mock historical data for now
        
        # Determine number of data points based on period
        period_days = {
            "1D": 1,
            "1W": 7,
            "1M": 30,
            "3M": 90,
            "6M": 180,
            "1Y": 365
        }.get(period, 30)
        
        dates = []
        prices = []
        base_price = 3500  # Starting price
        
        for i in range(period_days):
            date = datetime.now() - timedelta(days=period_days-i-1)
            dates.append(date.strftime("%Y-%m-%d"))
            # Simulate price movement
            change = random.uniform(-50, 50)
            base_price += change
            prices.append(round(base_price, 2))
        
        return {
            "symbol": symbol,
            "period": period,
            "dates": dates,
            "prices": prices
        }
    
    except Exception as e:
        logger.error(f"Error getting historical data for {symbol}: {e}")
        raise HTTPException(status_code=500, detail="Failed to get historical data")

@router.get("/{symbol}/ai-analysis")
async def get_stock_ai_analysis(
    symbol: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get AI analysis for a stock
    """
    try:
        # Mock AI analysis for now
        stock_service = StockService(db)
        stock_info = await stock_service.get_stock_info(symbol, "NSE")
        
        if not stock_info:
            raise NotFoundError("Stock", symbol)
        
        # Generate mock AI analysis
        recommendation = "BUY" if stock_info.day_change_percent > 0 else "HOLD"
        current_price = stock_info.current_price
        
        return {
            "symbol": symbol,
            "recommendation": recommendation,
            "summary": f"{stock_info.company_name} is showing {'positive' if stock_info.day_change_percent > 0 else 'stable'} momentum with a {abs(stock_info.day_change_percent):.2f}% change. The stock is trading at ₹{current_price:.2f} with strong volume support.",
            "key_points": [
                f"Current RSI at {stock_info.technical.rsi:.1f} indicates {'overbought' if stock_info.technical.rsi > 70 else 'oversold' if stock_info.technical.rsi < 30 else 'neutral'} conditions",
                f"P/E ratio of {stock_info.fundamentals.pe_ratio:.2f} compared to industry average",
                "Technical indicators suggest short-term bullish trend",
                "Strong institutional holding provides stability"
            ],
            "targets": {
                "short_term": current_price * 1.05,
                "medium_term": current_price * 1.10,
                "long_term": current_price * 1.20
            },
            "risk_level": "MEDIUM",
            "confidence_score": 75
        }
    
    except NotFoundError:
        raise
    except Exception as e:
        logger.error(f"Error getting AI analysis for {symbol}: {e}")
        raise HTTPException(status_code=500, detail="Failed to get AI analysis")