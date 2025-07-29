"""
Stock service for business logic
"""

import asyncio
from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, or_
from datetime import datetime, timedelta
import yfinance as yf
import pandas as pd

from ..database.models import Stock, PriceHistory, User
from ..models.stock_models import (
    StockInfo, StockAnalysisRequest, StockAnalysisResponse,
    RecommendationRequest, RecommendationResponse, StockRecommendation,
    SearchStocksRequest, SearchStocksResponse, MarketOverviewResponse,
    StockComparisonRequest, StockComparisonResponse,
    PriceHistoryRequest, PriceHistoryResponse, PriceData,
    TechnicalIndicators, FundamentalData, Exchange, RecommendationType
)
from ..core.exceptions import NotFoundError, ExternalAPIError, ValidationError
from ..core.logging import LoggerMixin
from ..core.simple_config import settings

class StockService(LoggerMixin):
    """
    Service class for stock-related operations
    """
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.top_indian_stocks = [
            "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "ICICIBANK.NS", "HINDUNILVR.NS",
            "INFY.NS", "ITC.NS", "SBIN.NS", "BHARTIARTL.NS", "KOTAKBANK.NS",
            "LT.NS", "ASIANPAINT.NS", "AXISBANK.NS", "MARUTI.NS", "SUNPHARMA.NS",
            "ULTRACEMCO.NS", "TITAN.NS", "NESTLEIND.NS", "WIPRO.NS", "TECHM.NS"
        ]
    
    async def get_market_overview(self) -> MarketOverviewResponse:
        """
        Get comprehensive market overview
        """
        self.log_method_entry("get_market_overview")
        
        try:
            # Check if market is open (Indian market hours)
            current_time = datetime.now()
            market_open = current_time.replace(hour=9, minute=15, second=0, microsecond=0)
            market_close = current_time.replace(hour=15, minute=30, second=0, microsecond=0)
            
            is_market_open = (
                current_time.weekday() < 5 and  # Monday to Friday
                market_open <= current_time <= market_close
            )
            
            market_status = "OPEN" if is_market_open else "CLOSED"
            
            # Get indices data (would typically come from a real API)
            indices = {
                "NIFTY50": {"value": 22000.0, "change": 150.5, "change_percent": 0.69},
                "SENSEX": {"value": 72500.0, "change": 450.2, "change_percent": 0.62},
                "BANKNIFTY": {"value": 48000.0, "change": -200.1, "change_percent": -0.42}
            }
            
            # Get top stocks from database
            top_gainers = await self._get_top_stocks_by_change(limit=5, ascending=False)
            top_losers = await self._get_top_stocks_by_change(limit=5, ascending=True)
            most_active = await self._get_most_active_stocks(limit=5)
            
            # Determine market sentiment
            avg_change = sum([stock.day_change_percent or 0 for stock in top_gainers + top_losers]) / 10
            market_sentiment = "BULLISH" if avg_change > 0.5 else "BEARISH" if avg_change < -0.5 else "NEUTRAL"
            
            return MarketOverviewResponse(
                market_status=market_status,
                indices=indices,
                top_gainers=[self._stock_to_info(stock) for stock in top_gainers],
                top_losers=[self._stock_to_info(stock) for stock in top_losers],
                most_active=[self._stock_to_info(stock) for stock in most_active],
                market_sentiment=market_sentiment,
                key_events=["Q3 earnings season ongoing", "RBI policy meeting next week"]
            )
            
        except Exception as e:
            self.log_error(e, {"method": "get_market_overview"})
            raise ExternalAPIError("Market Data", str(e))
    
    async def search_stocks(self, request: SearchStocksRequest) -> SearchStocksResponse:
        """
        Search stocks by query
        """
        self.log_method_entry("search_stocks", query=request.query)
        
        try:
            query = select(Stock).where(Stock.is_active == True)
            
            # Add search filters
            search_term = f"%{request.query.upper()}%"
            query = query.where(
                or_(
                    Stock.symbol.ilike(search_term),
                    Stock.company_name.ilike(search_term),
                    Stock.sector.ilike(search_term)
                )
            )
            
            # Add exchange filter
            if request.exchange:
                query = query.where(Stock.exchange == request.exchange.value)
            
            # Add sector filter
            if request.sector:
                query = query.where(Stock.sector.ilike(f"%{request.sector}%"))
            
            # Apply limit
            query = query.limit(request.limit)
            
            result = await self.db.execute(query)
            stocks = result.scalars().all()
            
            return SearchStocksResponse(
                query=request.query,
                results=[self._stock_to_info(stock) for stock in stocks],
                total_found=len(stocks)
            )
            
        except Exception as e:
            self.log_error(e, {"method": "search_stocks", "query": request.query})
            raise
    
    async def get_stock_info(self, symbol: str, exchange: str = "NSE") -> Optional[StockInfo]:
        """
        Get detailed stock information
        """
        self.log_method_entry("get_stock_info", symbol=symbol, exchange=exchange)
        
        try:
            # Check database first
            query = select(Stock).where(
                and_(
                    Stock.symbol == symbol.upper(),
                    Stock.exchange == exchange,
                    Stock.is_active == True
                )
            )
            
            result = await self.db.execute(query)
            stock = result.scalar_one_or_none()
            
            if not stock:
                # Try to fetch from external API and create new record
                stock = await self._fetch_and_create_stock(symbol, exchange)
                if not stock:
                    return None
            else:
                # Update stock data if it's older than 5 minutes
                if (datetime.utcnow() - stock.last_updated).seconds > 300:
                    await self._update_stock_market_data(stock)
            
            return self._stock_to_info(stock)
            
        except Exception as e:
            self.log_error(e, {"method": "get_stock_info", "symbol": symbol})
            raise
    
    async def analyze_stock(self, request: StockAnalysisRequest, ai_service) -> StockAnalysisResponse:
        """
        Perform comprehensive stock analysis
        """
        self.log_method_entry("analyze_stock", symbol=request.symbol)
        
        try:
            # Get stock information
            stock_info = await self.get_stock_info(request.symbol, request.exchange.value)
            if not stock_info:
                raise NotFoundError("Stock", request.symbol)
            
            # Get additional analysis data
            analysis_data = {
                "stock_info": stock_info,
                "technical_analysis": None,
                "fundamental_analysis": None,
                "news_impact": None
            }
            
            if request.include_technical:
                analysis_data["technical_analysis"] = await self._get_technical_analysis(request.symbol)
            
            if request.include_fundamental:
                analysis_data["fundamental_analysis"] = await self._get_fundamental_analysis(request.symbol)
            
            if request.include_news:
                analysis_data["news_impact"] = await self._get_news_impact(request.symbol)
            
            # Generate AI analysis
            ai_analysis = await ai_service.analyze_stock(analysis_data)
            
            # Calculate target price and recommendation
            target_price = stock_info.current_price * (1 + ai_analysis["expected_return"] / 100)
            stop_loss = stock_info.current_price * 0.95  # 5% stop loss
            
            return StockAnalysisResponse(
                stock_info=stock_info,
                ai_analysis=ai_analysis["analysis"],
                recommendation=RecommendationType(ai_analysis["recommendation"]),
                target_price=target_price,
                stop_loss=stop_loss,
                confidence_score=ai_analysis["confidence_score"],
                upside_potential=ai_analysis["expected_return"],
                risk_factors=ai_analysis.get("risk_factors", []),
                key_catalysts=ai_analysis.get("key_catalysts", [])
            )
            
        except Exception as e:
            self.log_error(e, {"method": "analyze_stock", "symbol": request.symbol})
            raise
    
    async def get_recommendations(self, request: RecommendationRequest, ai_service) -> RecommendationResponse:
        """
        Generate AI-powered stock recommendations
        """
        self.log_method_entry("get_recommendations", amount=request.investment_amount)
        
        try:
            # Get candidate stocks based on criteria
            candidates = await self._get_recommendation_candidates(request)
            
            # Analyze each candidate with AI
            recommendations = []
            for stock in candidates[:10]:  # Limit to top 10 candidates
                try:
                    stock_info = self._stock_to_info(stock)
                    
                    # Get AI analysis
                    analysis_data = {"stock_info": stock_info}
                    ai_analysis = await ai_service.analyze_stock(analysis_data)
                    
                    # Calculate position size
                    position_size = min(
                        request.investment_amount / request.max_stocks,
                        request.investment_amount * 0.3  # Max 30% in single stock
                    )
                    
                    recommendation = StockRecommendation(
                        stock_info=stock_info,
                        recommendation=RecommendationType(ai_analysis["recommendation"]),
                        entry_price=stock_info.current_price,
                        target_price=stock_info.current_price * (1 + ai_analysis["expected_return"] / 100),
                        stop_loss=stock_info.current_price * 0.95,
                        position_size=position_size,
                        ai_score=ai_analysis["confidence_score"],
                        analysis=ai_analysis["analysis"],
                        upside_percent=ai_analysis["expected_return"]
                    )
                    
                    recommendations.append(recommendation)
                    
                except Exception as e:
                    self.logger.warning(f"Failed to analyze {stock.symbol}: {e}")
                    continue
            
            # Sort by AI score and take top recommendations
            recommendations.sort(key=lambda x: x.ai_score, reverse=True)
            final_recommendations = recommendations[:request.max_stocks]
            
            # Calculate portfolio allocation
            total_allocation = sum(rec.position_size for rec in final_recommendations)
            portfolio_allocation = {}
            
            for rec in final_recommendations:
                sector = rec.stock_info.sector or "Others"
                if sector in portfolio_allocation:
                    portfolio_allocation[sector] += rec.position_size
                else:
                    portfolio_allocation[sector] = rec.position_size
            
            # Convert to percentages
            for sector in portfolio_allocation:
                portfolio_allocation[sector] = (portfolio_allocation[sector] / total_allocation) * 100
            
            # Calculate expected return
            expected_return = sum(
                rec.upside_percent * (rec.position_size / total_allocation)
                for rec in final_recommendations
            )
            
            return RecommendationResponse(
                total_amount=request.investment_amount,
                risk_level=request.risk_level,
                recommendations=final_recommendations,
                portfolio_allocation=portfolio_allocation,
                risk_summary=f"Portfolio aligned with {request.risk_level.value} risk profile",
                expected_return=expected_return
            )
            
        except Exception as e:
            self.log_error(e, {"method": "get_recommendations"})
            raise
    
    async def compare_stocks(self, request: StockComparisonRequest, ai_service) -> StockComparisonResponse:
        """
        Compare multiple stocks
        """
        self.log_method_entry("compare_stocks", symbols=request.symbols)
        
        try:
            comparison_data = {}
            
            for symbol in request.symbols:
                stock_info = await self.get_stock_info(symbol)
                if stock_info:
                    comparison_data[symbol] = {
                        "current_price": stock_info.current_price,
                        "day_change_percent": stock_info.day_change_percent,
                        "pe_ratio": stock_info.fundamentals.pe_ratio if stock_info.fundamentals else None,
                        "market_cap": stock_info.fundamentals.market_cap if stock_info.fundamentals else None,
                        "sector": stock_info.sector
                    }
            
            # Generate AI comparison
            ai_analysis = await ai_service.compare_stocks(comparison_data)
            
            return StockComparisonResponse(
                symbols=request.symbols,
                comparison_data=comparison_data,
                ai_analysis=ai_analysis["analysis"],
                recommendation=ai_analysis["recommendation"]
            )
            
        except Exception as e:
            self.log_error(e, {"method": "compare_stocks"})
            raise
    
    async def get_price_history(self, request: PriceHistoryRequest) -> PriceHistoryResponse:
        """
        Get historical price data
        """
        self.log_method_entry("get_price_history", symbol=request.symbol)
        
        try:
            # For now, use yfinance directly
            # In production, this would come from your database
            ticker_symbol = f"{request.symbol}.{request.exchange.value}"
            
            ticker = yf.Ticker(ticker_symbol)
            hist = ticker.history(period=request.period, interval=request.interval)
            
            if hist.empty:
                raise NotFoundError("Price History", request.symbol)
            
            # Convert to our format
            price_data = []
            for date, row in hist.iterrows():
                price_data.append(PriceData(
                    date=date,
                    open_price=row['Open'],
                    high_price=row['High'],
                    low_price=row['Low'],
                    close_price=row['Close'],
                    volume=int(row['Volume'])
                ))
            
            # Calculate summary statistics
            closes = [p.close_price for p in price_data]
            summary = {
                "total_records": len(price_data),
                "start_price": closes[0] if closes else 0,
                "end_price": closes[-1] if closes else 0,
                "min_price": min(closes) if closes else 0,
                "max_price": max(closes) if closes else 0,
                "total_return_percent": ((closes[-1] - closes[0]) / closes[0] * 100) if len(closes) >= 2 else 0
            }
            
            return PriceHistoryResponse(
                symbol=request.symbol,
                period=request.period,
                interval=request.interval,
                data=price_data,
                summary=summary
            )
            
        except Exception as e:
            self.log_error(e, {"method": "get_price_history", "symbol": request.symbol})
            raise ExternalAPIError("Price Data", str(e))
    
    # Helper methods
    async def _get_top_stocks_by_change(self, limit: int, ascending: bool = False) -> List[Stock]:
        """Get top stocks by day change"""
        order_by = Stock.day_change_percent.asc() if ascending else Stock.day_change_percent.desc()
        
        query = select(Stock).where(
            and_(
                Stock.is_active == True,
                Stock.day_change_percent.isnot(None)
            )
        ).order_by(order_by).limit(limit)
        
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def _get_most_active_stocks(self, limit: int) -> List[Stock]:
        """Get most active stocks by volume"""
        query = select(Stock).where(
            and_(
                Stock.is_active == True,
                Stock.volume.isnot(None)
            )
        ).order_by(Stock.volume.desc()).limit(limit)
        
        result = await self.db.execute(query)
        return result.scalars().all()
    
    def _stock_to_info(self, stock: Stock) -> StockInfo:
        """Convert Stock model to StockInfo response"""
        technical = TechnicalIndicators(
            rsi=stock.rsi,
            macd=stock.macd,
            macd_signal=stock.macd_signal,
            bb_upper=stock.bb_upper,
            bb_middle=stock.bb_middle,
            bb_lower=stock.bb_lower
        ) if stock.rsi is not None else None
        
        fundamentals = FundamentalData(
            pe_ratio=stock.pe_ratio,
            pb_ratio=stock.pb_ratio,
            dividend_yield=stock.dividend_yield,
            eps=stock.eps,
            book_value=stock.book_value,
            market_cap=stock.market_cap
        ) if stock.pe_ratio is not None else None
        
        return StockInfo(
            id=stock.id,
            symbol=stock.symbol,
            company_name=stock.company_name,
            exchange=Exchange(stock.exchange),
            sector=stock.sector,
            industry=stock.industry,
            current_price=stock.current_price,
            previous_close=stock.previous_close,
            day_change=stock.day_change,
            day_change_percent=stock.day_change_percent,
            volume=stock.volume,
            technical=technical,
            fundamentals=fundamentals,
            last_updated=stock.last_updated,
            is_active=stock.is_active
        )
    
    async def _fetch_and_create_stock(self, symbol: str, exchange: str) -> Optional[Stock]:
        """Fetch stock data from external API and create database record"""
        try:
            # Use mock data to avoid rate limiting
            mock_data = self._get_mock_stock_data(symbol, exchange)
            
            if not mock_data:
                # Try Yahoo Finance as fallback (with rate limit protection)
                try:
                    ticker_symbol = f"{symbol}.{exchange}"
                    ticker = yf.Ticker(ticker_symbol)
                    info = ticker.info
                    
                    if not info or 'regularMarketPrice' not in info:
                        return None
                    
                    stock_data = {
                        'symbol': symbol.upper(),
                        'company_name': info.get('longName', symbol),
                        'exchange': exchange,
                        'sector': info.get('sector'),
                        'industry': info.get('industry'),
                        'current_price': info.get('regularMarketPrice'),
                        'previous_close': info.get('previousClose'),
                        'day_change': info.get('regularMarketChange'),
                        'day_change_percent': info.get('regularMarketChangePercent'),
                        'volume': info.get('regularMarketVolume'),
                        'market_cap': info.get('marketCap'),
                        'pe_ratio': info.get('trailingPE'),
                        'pb_ratio': info.get('priceToBook'),
                        'dividend_yield': info.get('dividendYield'),
                        'eps': info.get('trailingEps'),
                        'book_value': info.get('bookValue')
                    }
                except Exception as e:
                    self.logger.warning(f"Yahoo Finance failed for {symbol}: {e}. Using mock data.")
                    stock_data = mock_data
            else:
                stock_data = mock_data
            
            stock = Stock(
                symbol=stock_data['symbol'],
                company_name=stock_data['company_name'],
                exchange=stock_data['exchange'],
                sector=stock_data['sector'],
                industry=stock_data['industry'],
                current_price=stock_data['current_price'],
                previous_close=stock_data['previous_close'],
                day_change=stock_data['day_change'],
                day_change_percent=stock_data['day_change_percent'],
                volume=stock_data['volume'],
                market_cap=stock_data['market_cap'],
                pe_ratio=stock_data['pe_ratio'],
                pb_ratio=stock_data['pb_ratio'],
                dividend_yield=stock_data['dividend_yield'],
                eps=stock_data['eps'],
                book_value=stock_data['book_value'],
                last_updated=datetime.utcnow()
            )
            
            self.db.add(stock)
            await self.db.commit()
            await self.db.refresh(stock)
            
            return stock
            
        except Exception as e:
            self.logger.error(f"Failed to fetch and create stock {symbol}: {e}")
            return None
    
    async def _update_stock_market_data(self, stock: Stock):
        """Update stock market data"""
        try:
            # Use mock data to avoid rate limiting
            mock_data = self._get_mock_stock_data(stock.symbol, stock.exchange)
            
            if mock_data:
                # Simulate price movement
                import random
                change_percent = random.uniform(-3, 3)
                stock.current_price = stock.previous_close * (1 + change_percent / 100)
                stock.day_change = stock.current_price - stock.previous_close
                stock.day_change_percent = change_percent
                stock.volume = int(mock_data['volume'] * random.uniform(0.8, 1.2))
                stock.last_updated = datetime.utcnow()
                
                await self.db.commit()
            else:
                # Try Yahoo Finance with rate limit protection
                try:
                    ticker_symbol = f"{stock.symbol}.{stock.exchange}"
                    ticker = yf.Ticker(ticker_symbol)
                    info = ticker.info
                    
                    if info and 'regularMarketPrice' in info:
                        stock.current_price = info.get('regularMarketPrice')
                        stock.previous_close = info.get('previousClose')
                        stock.day_change = info.get('regularMarketChange')
                        stock.day_change_percent = info.get('regularMarketChangePercent')
                        stock.volume = info.get('regularMarketVolume')
                        stock.last_updated = datetime.utcnow()
                        
                        await self.db.commit()
                except Exception as e:
                    self.logger.warning(f"Yahoo Finance update failed for {stock.symbol}: {e}")
                
        except Exception as e:
            self.logger.error(f"Failed to update stock data for {stock.symbol}: {e}")
    
    async def _get_recommendation_candidates(self, request: RecommendationRequest) -> List[Stock]:
        """Get candidate stocks for recommendations"""
        query = select(Stock).where(
            and_(
                Stock.is_active == True,
                Stock.current_price.isnot(None)
            )
        )
        
        # Filter by sectors if specified
        if request.sectors:
            query = query.where(Stock.sector.in_(request.sectors))
        
        # Exclude specified stocks
        if request.exclude_stocks:
            query = query.where(~Stock.symbol.in_([s.upper() for s in request.exclude_stocks]))
        
        # Order by market cap for stability
        query = query.order_by(Stock.market_cap.desc().nulls_last())
        
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def _get_technical_analysis(self, symbol: str) -> Dict[str, Any]:
        """Get technical analysis for a stock"""
        # Placeholder - implement actual technical analysis
        return {
            "trend": "BULLISH",
            "momentum": "STRONG",
            "support_levels": [100, 95, 90],
            "resistance_levels": [110, 115, 120]
        }
    
    async def _get_fundamental_analysis(self, symbol: str) -> Dict[str, Any]:
        """Get fundamental analysis for a stock"""
        # Placeholder - implement actual fundamental analysis
        return {
            "valuation": "FAIR",
            "financial_health": "STRONG",
            "growth_prospects": "GOOD"
        }
    
    async def _get_news_impact(self, symbol: str) -> Dict[str, Any]:
        """Get news impact analysis for a stock"""
        # Placeholder - implement actual news analysis
        return {
            "sentiment": "POSITIVE",
            "impact_score": 7.5,
            "key_news": ["Q3 earnings beat expectations", "New product launch announced"]
        }
    
    # Background tasks
    async def update_stock_data_background(self, symbol: str, exchange: str):
        """Background task to update stock data"""
        try:
            stock_info = await self.get_stock_info(symbol, exchange)
            self.logger.info(f"Updated stock data for {symbol}")
        except Exception as e:
            self.logger.error(f"Failed to update stock data in background for {symbol}: {e}")
    
    async def save_recommendations_background(self, recommendations: RecommendationResponse):
        """Background task to save recommendations"""
        try:
            # In production, save to user's recommendation history
            self.logger.info(f"Saved {len(recommendations.recommendations)} recommendations")
        except Exception as e:
            self.logger.error(f"Failed to save recommendations in background: {e}")
    
    async def bulk_update_stocks(self, symbols: Optional[List[str]] = None):
        """Background task for bulk stock updates"""
        try:
            if not symbols:
                # Get all active stocks
                query = select(Stock).where(Stock.is_active == True)
                result = await self.db.execute(query)
                stocks = result.scalars().all()
                symbols = [stock.symbol for stock in stocks]
            
            # Update in batches to avoid overwhelming the API
            batch_size = 10
            for i in range(0, len(symbols), batch_size):
                batch = symbols[i:i + batch_size]
                await asyncio.gather(*[
                    self.update_stock_data_background(symbol, "NSE")
                    for symbol in batch
                ], return_exceptions=True)
                
                # Wait between batches
                await asyncio.sleep(1)
            
            self.logger.info(f"Completed bulk update for {len(symbols)} stocks")
            
        except Exception as e:
            self.logger.error(f"Failed bulk stock update: {e}")
    
    # Additional helper methods for watchlist functionality
    async def add_to_watchlist(self, user_id: str, symbol: str, exchange: str) -> bool:
        """Add stock to user watchlist"""
        # Implementation would depend on user authentication system
        return True
    
    async def remove_from_watchlist(self, user_id: str, symbol: str, exchange: str) -> bool:
        """Remove stock from user watchlist"""
        # Implementation would depend on user authentication system
        return True
    
    async def get_user_watchlist(self, user_id: str) -> List[StockInfo]:
        """Get user watchlist"""
        # Implementation would depend on user authentication system
        return []
    
    async def get_sectors_overview(self) -> Dict[str, Any]:
        """Get sector-wise overview"""
        query = select(
            Stock.sector,
            func.count(Stock.id).label('count'),
            func.avg(Stock.day_change_percent).label('avg_change')
        ).where(
            and_(
                Stock.is_active == True,
                Stock.sector.isnot(None)
            )
        ).group_by(Stock.sector)
        
        result = await self.db.execute(query)
        sectors = result.all()
        
        return {
            "sectors": [
                {
                    "name": sector.sector,
                    "stock_count": sector.count,
                    "avg_change_percent": round(sector.avg_change or 0, 2)
                }
                for sector in sectors
            ]
        }
    
    async def get_top_stocks(self, category: str, limit: int) -> List[StockInfo]:
        """Get top stocks by category"""
        if category == "gainers":
            stocks = await self._get_top_stocks_by_change(limit, ascending=False)
        elif category == "losers":
            stocks = await self._get_top_stocks_by_change(limit, ascending=True)
        elif category == "volume":
            stocks = await self._get_most_active_stocks(limit)
        else:
            # Default to gainers
            stocks = await self._get_top_stocks_by_change(limit, ascending=False)
        
        return [self._stock_to_info(stock) for stock in stocks]
    
    def _get_mock_stock_data(self, symbol: str, exchange: str) -> Optional[Dict[str, Any]]:
        """Get mock stock data for common Indian stocks"""
        # Mock data for popular Indian stocks
        mock_stocks = {
            "TCS": {
                "symbol": "TCS",
                "company_name": "Tata Consultancy Services Limited",
                "exchange": exchange,
                "sector": "Information Technology",
                "industry": "IT Services & Consulting",
                "current_price": 3650.50,
                "previous_close": 3535.75,
                "day_change": 114.75,
                "day_change_percent": 3.25,
                "volume": 2543678,
                "market_cap": 13.35e12,
                "pe_ratio": 28.45,
                "pb_ratio": 11.23,
                "dividend_yield": 1.45,
                "eps": 128.35,
                "book_value": 325.12
            },
            "INFY": {
                "symbol": "INFY",
                "company_name": "Infosys Limited",
                "exchange": exchange,
                "sector": "Information Technology",
                "industry": "IT Services & Consulting",
                "current_price": 1425.30,
                "previous_close": 1398.50,
                "day_change": 26.80,
                "day_change_percent": 1.92,
                "volume": 4875432,
                "market_cap": 5.89e12,
                "pe_ratio": 24.32,
                "pb_ratio": 7.85,
                "dividend_yield": 2.35,
                "eps": 58.65,
                "book_value": 181.55
            },
            "RELIANCE": {
                "symbol": "RELIANCE",
                "company_name": "Reliance Industries Limited",
                "exchange": exchange,
                "sector": "Energy",
                "industry": "Oil & Gas Refining & Marketing",
                "current_price": 2485.60,
                "previous_close": 2510.25,
                "day_change": -24.65,
                "day_change_percent": -0.98,
                "volume": 6543210,
                "market_cap": 16.75e12,
                "pe_ratio": 25.67,
                "pb_ratio": 2.45,
                "dividend_yield": 0.35,
                "eps": 96.85,
                "book_value": 1014.53
            },
            "HDFCBANK": {
                "symbol": "HDFCBANK",
                "company_name": "HDFC Bank Limited",
                "exchange": exchange,
                "sector": "Financials",
                "industry": "Banks",
                "current_price": 1680.45,
                "previous_close": 1655.30,
                "day_change": 25.15,
                "day_change_percent": 1.52,
                "volume": 5432109,
                "market_cap": 9.28e12,
                "pe_ratio": 19.85,
                "pb_ratio": 3.25,
                "dividend_yield": 1.15,
                "eps": 84.65,
                "book_value": 517.06
            },
            "ICICIBANK": {
                "symbol": "ICICIBANK",
                "company_name": "ICICI Bank Limited",
                "exchange": exchange,
                "sector": "Financials",
                "industry": "Banks",
                "current_price": 985.75,
                "previous_close": 978.40,
                "day_change": 7.35,
                "day_change_percent": 0.75,
                "volume": 8765432,
                "market_cap": 6.92e12,
                "pe_ratio": 18.95,
                "pb_ratio": 2.85,
                "dividend_yield": 0.85,
                "eps": 52.03,
                "book_value": 345.88
            }
        }
        
        # Return mock data if available
        return mock_stocks.get(symbol.upper())