"""
Initialize database with common Indian stocks
"""

import asyncio
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from .database import async_engine, get_db
from .models import Stock
import logging

logger = logging.getLogger(__name__)

# Common Indian stocks data
INDIAN_STOCKS = [
    {
        "symbol": "TCS",
        "company_name": "Tata Consultancy Services Limited",
        "exchange": "NSE",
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
        "book_value": 325.12,
        "rsi": 65.5,
        "macd": 12.5,
        "macd_signal": 10.8
    },
    {
        "symbol": "INFY",
        "company_name": "Infosys Limited",
        "exchange": "NSE",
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
        "book_value": 181.55,
        "rsi": 58.3,
        "macd": 8.2,
        "macd_signal": 7.5
    },
    {
        "symbol": "RELIANCE",
        "company_name": "Reliance Industries Limited",
        "exchange": "NSE",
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
        "book_value": 1014.53,
        "rsi": 45.2,
        "macd": -5.3,
        "macd_signal": -3.8
    },
    {
        "symbol": "HDFCBANK",
        "company_name": "HDFC Bank Limited",
        "exchange": "NSE",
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
        "book_value": 517.06,
        "rsi": 62.1,
        "macd": 9.7,
        "macd_signal": 8.9
    },
    {
        "symbol": "ICICIBANK",
        "company_name": "ICICI Bank Limited",
        "exchange": "NSE",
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
        "book_value": 345.88,
        "rsi": 55.7,
        "macd": 4.2,
        "macd_signal": 3.8
    },
    {
        "symbol": "WIPRO",
        "company_name": "Wipro Limited",
        "exchange": "NSE",
        "sector": "Information Technology",
        "industry": "IT Services & Consulting",
        "current_price": 485.60,
        "previous_close": 478.90,
        "day_change": 6.70,
        "day_change_percent": 1.40,
        "volume": 3456789,
        "market_cap": 2.67e12,
        "pe_ratio": 22.15,
        "pb_ratio": 3.85,
        "dividend_yield": 1.25,
        "eps": 21.92,
        "book_value": 126.11,
        "rsi": 59.3,
        "macd": 3.2,
        "macd_signal": 2.9
    },
    {
        "symbol": "BHARTIARTL",
        "company_name": "Bharti Airtel Limited",
        "exchange": "NSE",
        "sector": "Communication Services",
        "industry": "Telecom Services",
        "current_price": 895.25,
        "previous_close": 888.50,
        "day_change": 6.75,
        "day_change_percent": 0.76,
        "volume": 4567890,
        "market_cap": 5.35e12,
        "pe_ratio": 45.32,
        "pb_ratio": 5.12,
        "dividend_yield": 0.45,
        "eps": 19.75,
        "book_value": 174.80,
        "rsi": 52.8,
        "macd": 2.1,
        "macd_signal": 1.8
    },
    {
        "symbol": "SBIN",
        "company_name": "State Bank of India",
        "exchange": "NSE",
        "sector": "Financials",
        "industry": "Banks",
        "current_price": 625.80,
        "previous_close": 618.40,
        "day_change": 7.40,
        "day_change_percent": 1.20,
        "volume": 12345678,
        "market_cap": 5.59e12,
        "pe_ratio": 12.85,
        "pb_ratio": 1.45,
        "dividend_yield": 1.85,
        "eps": 48.70,
        "book_value": 431.58,
        "rsi": 61.2,
        "macd": 5.8,
        "macd_signal": 5.2
    }
]

async def init_stocks(db: AsyncSession):
    """Initialize database with common stocks"""
    try:
        from sqlalchemy import select
        
        for stock_data in INDIAN_STOCKS:
            # Check if stock already exists
            result = await db.execute(
                select(Stock).where(
                    Stock.symbol == stock_data["symbol"],
                    Stock.exchange == stock_data["exchange"]
                )
            )
            existing = result.scalar_one_or_none()
            
            if not existing:
                stock = Stock(**stock_data, last_updated=datetime.utcnow())
                db.add(stock)
                logger.info(f"Added stock: {stock_data['symbol']}")
            else:
                # Update existing stock
                for key, value in stock_data.items():
                    setattr(existing, key, value)
                existing.last_updated = datetime.utcnow()
                logger.info(f"Updated stock: {stock_data['symbol']}")
        
        await db.commit()
        logger.info("Stock initialization completed")
        
    except Exception as e:
        logger.error(f"Error initializing stocks: {e}")
        await db.rollback()
        raise

async def main():
    """Run stock initialization"""
    async with async_engine.begin() as conn:
        # Get a session
        async for session in get_db():
            await init_stocks(session)
            break

if __name__ == "__main__":
    asyncio.run(main())