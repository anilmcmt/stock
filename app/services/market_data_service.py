"""
Market data service for fetching real-time and historical data
"""

import asyncio
import aiohttp
import yfinance as yf
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import pandas as pd

from ..core.logging import LoggerMixin
from ..core.simple_config import settings
from ..core.exceptions import ExternalAPIError, NotFoundError

class MarketDataService(LoggerMixin):
    """
    Service for fetching market data from multiple sources
    """
    
    def __init__(self):
        self.data_sources = {
            "yfinance": self._fetch_yfinance_data,
            "alpha_vantage": self._fetch_alpha_vantage_data,
            "polygon": self._fetch_polygon_data,
        }
        
        self.session = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def get_stock_data(self, symbol: str, exchange: str = "NSE") -> Dict[str, Any]:
        """
        Get current stock data with fallback to multiple sources
        """
        self.log_method_entry("get_stock_data", symbol=symbol, exchange=exchange)
        
        errors = []
        
        # Try each data source in order of preference
        for source_name, source_func in self.data_sources.items():
            try:
                data = await source_func(symbol, exchange)
                if data and data.get("current_price") is not None:
                    data["data_source"] = source_name
                    self.logger.info(f"Successfully fetched {symbol} data from {source_name}")
                    return data
                    
            except Exception as e:
                error_msg = f"{source_name}: {str(e)}"
                errors.append(error_msg)
                self.logger.warning(f"Failed to fetch {symbol} from {source_name}: {e}")
                continue
        
        # If all sources failed
        raise ExternalAPIError(
            "Market Data", 
            f"All data sources failed for {symbol}: {'; '.join(errors)}"
        )
    
    async def get_historical_data(
        self, 
        symbol: str, 
        period: str = "1y", 
        interval: str = "1d",
        exchange: str = "NSE"
    ) -> pd.DataFrame:
        """
        Get historical stock data
        """
        self.log_method_entry("get_historical_data", symbol=symbol, period=period)
        
        try:
            # Use yfinance for historical data (most reliable)
            ticker_symbol = self._format_symbol(symbol, exchange)
            ticker = yf.Ticker(ticker_symbol)
            
            hist = await asyncio.to_thread(
                ticker.history,
                period=period,
                interval=interval
            )
            
            if hist.empty:
                raise NotFoundError("Historical Data", f"{symbol} for period {period}")
            
            return hist
            
        except Exception as e:
            self.log_error(e, {"symbol": symbol, "period": period})
            raise ExternalAPIError("Historical Data", str(e))
    
    async def get_multiple_stocks(self, symbols: List[str], exchange: str = "NSE") -> Dict[str, Dict[str, Any]]:
        """
        Get data for multiple stocks concurrently
        """
        self.log_method_entry("get_multiple_stocks", count=len(symbols))
        
        # Create tasks for concurrent execution
        tasks = [
            self.get_stock_data(symbol, exchange)
            for symbol in symbols
        ]
        
        # Execute with some concurrency control
        semaphore = asyncio.Semaphore(5)  # Limit to 5 concurrent requests
        
        async def bounded_fetch(symbol, task):
            async with semaphore:
                try:
                    return symbol, await task
                except Exception as e:
                    self.logger.warning(f"Failed to fetch {symbol}: {e}")
                    return symbol, None
        
        results = await asyncio.gather(*[
            bounded_fetch(symbol, task) 
            for symbol, task in zip(symbols, tasks)
        ], return_exceptions=True)
        
        # Filter successful results
        stock_data = {}
        for symbol, data in results:
            if data is not None:
                stock_data[symbol] = data
        
        return stock_data
    
    async def get_market_indices(self) -> Dict[str, Dict[str, float]]:
        """
        Get major Indian market indices
        """
        self.log_method_entry("get_market_indices")
        
        indices = {
            "NIFTY50": "^NSEI",
            "SENSEX": "^BSESN", 
            "BANKNIFTY": "^NSEBANK"
        }
        
        index_data = {}
        
        for index_name, symbol in indices.items():
            try:
                ticker = yf.Ticker(symbol)
                info = await asyncio.to_thread(ticker.info)
                
                index_data[index_name] = {
                    "value": info.get("regularMarketPrice", 0),
                    "change": info.get("regularMarketChange", 0),
                    "change_percent": info.get("regularMarketChangePercent", 0),
                    "previous_close": info.get("previousClose", 0)
                }
                
            except Exception as e:
                self.logger.warning(f"Failed to fetch {index_name}: {e}")
                index_data[index_name] = {
                    "value": 0, "change": 0, "change_percent": 0, "previous_close": 0
                }
        
        return index_data
    
    async def health_check(self) -> Dict[str, Any]:
        """
        Check health of data sources
        """
        self.log_method_entry("health_check")
        
        # Test with RELIANCE stock
        test_symbol = "RELIANCE"
        
        source_status = {}
        working_sources = 0
        
        for source_name, source_func in self.data_sources.items():
            try:
                data = await source_func(test_symbol, "NSE")
                if data and data.get("current_price") is not None:
                    source_status[source_name] = {
                        "status": "healthy",
                        "response_time": "< 5s",
                        "last_price": data.get("current_price")
                    }
                    working_sources += 1
                else:
                    source_status[source_name] = {
                        "status": "unhealthy",
                        "error": "No data returned"
                    }
                    
            except Exception as e:
                source_status[source_name] = {
                    "status": "unhealthy",
                    "error": str(e)
                }
        
        overall_status = "ok" if working_sources > 0 else "error"
        
        return {
            "status": overall_status,
            "working_sources": working_sources,
            "total_sources": len(self.data_sources),
            "sources": source_status,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    # Private methods for different data sources
    
    async def _fetch_yfinance_data(self, symbol: str, exchange: str) -> Dict[str, Any]:
        """
        Fetch data using yfinance
        """
        ticker_symbol = self._format_symbol(symbol, exchange)
        ticker = yf.Ticker(ticker_symbol)
        
        # Get info and recent data
        info = await asyncio.to_thread(lambda: ticker.info)
        hist = await asyncio.to_thread(lambda: ticker.history(period="2d"))
        
        if not info or "regularMarketPrice" not in info:
            raise ValueError("No market data available")
        
        # Calculate change from history if available
        day_change = info.get("regularMarketChange")
        day_change_percent = info.get("regularMarketChangePercent")
        
        if not day_change and len(hist) >= 2:
            current_price = hist["Close"].iloc[-1]
            previous_close = hist["Close"].iloc[-2]
            day_change = current_price - previous_close
            day_change_percent = (day_change / previous_close) * 100
        
        return {
            "symbol": symbol,
            "company_name": info.get("longName", symbol),
            "current_price": info.get("regularMarketPrice"),
            "previous_close": info.get("previousClose"),
            "day_change": day_change,
            "day_change_percent": day_change_percent,
            "volume": info.get("regularMarketVolume"),
            "market_cap": info.get("marketCap"),
            "pe_ratio": info.get("trailingPE"),
            "pb_ratio": info.get("priceToBook"),
            "dividend_yield": info.get("dividendYield"),
            "eps": info.get("trailingEps"),
            "book_value": info.get("bookValue"),
            "sector": info.get("sector"),
            "industry": info.get("industry"),
            "exchange": exchange,
            "last_updated": datetime.utcnow()
        }
    
    async def _fetch_alpha_vantage_data(self, symbol: str, exchange: str) -> Dict[str, Any]:
        """
        Fetch data using Alpha Vantage API
        """
        if not settings.ALPHA_VANTAGE_API_KEY:
            raise ValueError("Alpha Vantage API key not configured")
        
        # Alpha Vantage uses different symbol format
        av_symbol = f"{symbol}.BSE" if exchange == "BSE" else symbol
        
        url = "https://www.alphavantage.co/query"
        params = {
            "function": "GLOBAL_QUOTE",
            "symbol": av_symbol,
            "apikey": settings.ALPHA_VANTAGE_API_KEY
        }
        
        if not self.session:
            self.session = aiohttp.ClientSession()
        
        async with self.session.get(url, params=params) as response:
            if response.status != 200:
                raise ValueError(f"Alpha Vantage API returned {response.status}")
            
            data = await response.json()
            
            if "Error Message" in data:
                raise ValueError(data["Error Message"])
            
            if "Global Quote" not in data:
                raise ValueError("Invalid response format")
            
            quote = data["Global Quote"]
            
            return {
                "symbol": symbol,
                "current_price": float(quote.get("05. price", 0)),
                "previous_close": float(quote.get("08. previous close", 0)),
                "day_change": float(quote.get("09. change", 0)),
                "day_change_percent": float(quote.get("10. change percent", "0%").replace("%", "")),
                "volume": int(quote.get("06. volume", 0)),
                "exchange": exchange,
                "last_updated": datetime.utcnow()
            }
    
    async def _fetch_polygon_data(self, symbol: str, exchange: str) -> Dict[str, Any]:
        """
        Fetch data using Polygon.io API
        """
        if not settings.POLYGON_API_KEY:
            raise ValueError("Polygon API key not configured")
        
        # Polygon doesn't support Indian stocks directly
        raise ValueError("Polygon API doesn't support Indian stocks")
    
    def _format_symbol(self, symbol: str, exchange: str) -> str:
        """
        Format symbol for different exchanges
        """
        symbol = symbol.upper()
        
        if exchange.upper() == "NSE":
            return f"{symbol}.NS"
        elif exchange.upper() == "BSE":
            return f"{symbol}.BO"
        else:
            return symbol
    
    async def get_sector_data(self) -> Dict[str, Any]:
        """
        Get sector-wise market data
        """
        # Major sector ETFs or representative stocks
        sector_symbols = {
            "Banking": "BANKNIFTY",
            "IT": "NIFTYNXT50", 
            "Pharma": "CNXPHARMA",
            "Auto": "CNXAUTO",
            "FMCG": "CNXFMCG"
        }
        
        sector_data = {}
        
        for sector_name, symbol in sector_symbols.items():
            try:
                data = await self.get_stock_data(symbol, "NSE")
                sector_data[sector_name] = {
                    "current_value": data.get("current_price"),
                    "day_change_percent": data.get("day_change_percent"),
                    "last_updated": data.get("last_updated")
                }
            except Exception as e:
                self.logger.warning(f"Failed to fetch {sector_name} data: {e}")
                sector_data[sector_name] = {
                    "current_value": 0,
                    "day_change_percent": 0,
                    "error": str(e)
                }
        
        return sector_data
    
    async def get_top_movers(self, limit: int = 10) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get top gainers and losers (simplified implementation)
        """
        # In a real implementation, this would fetch from a market data provider
        # For now, we'll simulate with some popular stocks
        
        popular_stocks = [
            "RELIANCE", "TCS", "HDFCBANK", "ICICIBANK", "INFY",
            "ITC", "SBIN", "BHARTIARTL", "KOTAKBANK", "LT"
        ]
        
        stock_data = await self.get_multiple_stocks(popular_stocks, "NSE")
        
        # Sort by day change percentage
        sorted_stocks = sorted(
            [(symbol, data) for symbol, data in stock_data.items() if data.get("day_change_percent") is not None],
            key=lambda x: x[1].get("day_change_percent", 0),
            reverse=True
        )
        
        gainers = [
            {
                "symbol": symbol,
                "current_price": data.get("current_price"),
                "day_change_percent": data.get("day_change_percent"),
                "volume": data.get("volume")
            }
            for symbol, data in sorted_stocks[:limit]
        ]
        
        losers = [
            {
                "symbol": symbol,
                "current_price": data.get("current_price"),
                "day_change_percent": data.get("day_change_percent"),
                "volume": data.get("volume")
            }
            for symbol, data in sorted_stocks[-limit:]
        ]
        
        return {
            "gainers": gainers,
            "losers": losers
        }