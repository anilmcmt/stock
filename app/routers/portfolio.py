"""
Portfolio Management Router
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from pydantic import BaseModel
import logging
import random
import uuid

logger = logging.getLogger(__name__)

router = APIRouter()

class AddHolding(BaseModel):
    symbol: str
    quantity: int
    purchase_price: float
    purchase_date: str

class AddWatchlist(BaseModel):
    symbol: str
    notes: Optional[str] = ""

# Mock data storage
holdings = [
    {
        "symbol": "TCS",
        "company_name": "Tata Consultancy Services",
        "quantity": 50,
        "avg_cost": 3400.00,
        "current_price": 3650.50,
        "investment": 170000.00,
        "current_value": 182525.00,
        "profit_loss": 12525.00,
        "profit_loss_percent": 7.37
    },
    {
        "symbol": "INFY",
        "company_name": "Infosys",
        "quantity": 100,
        "avg_cost": 1350.00,
        "current_price": 1425.30,
        "investment": 135000.00,
        "current_value": 142530.00,
        "profit_loss": 7530.00,
        "profit_loss_percent": 5.58
    }
]

watchlist = []
transactions = []

@router.get("/summary")
async def get_portfolio_summary():
    """Get portfolio summary"""
    try:
        total_investment = sum(h["investment"] for h in holdings)
        current_value = sum(h["current_value"] for h in holdings)
        total_returns = current_value - total_investment
        returns_percent = (total_returns / total_investment * 100) if total_investment > 0 else 0
        
        # Calculate today's change (mock)
        today_change = random.uniform(-5000, 8000)
        today_change_percent = (today_change / current_value * 100) if current_value > 0 else 0
        
        return {
            "total_investment": total_investment,
            "current_value": current_value,
            "total_returns": total_returns,
            "returns_percent": returns_percent,
            "today_change": today_change,
            "today_change_percent": today_change_percent,
            "total_holdings": len(holdings),
            "realized_gains": random.uniform(5000, 20000)
        }
    except Exception as e:
        logger.error(f"Error getting portfolio summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/holdings")
async def get_holdings():
    """Get all holdings"""
    try:
        # Update current prices with random fluctuation
        for holding in holdings:
            holding["current_price"] = holding["avg_cost"] * random.uniform(0.9, 1.15)
            holding["current_value"] = holding["current_price"] * holding["quantity"]
            holding["profit_loss"] = holding["current_value"] - holding["investment"]
            holding["profit_loss_percent"] = (holding["profit_loss"] / holding["investment"] * 100)
        
        return {"holdings": holdings}
    except Exception as e:
        logger.error(f"Error getting holdings: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/holdings")
async def add_holding(holding: AddHolding):
    """Add new holding"""
    try:
        new_holding = {
            "symbol": holding.symbol.upper(),
            "company_name": f"{holding.symbol} Company",
            "quantity": holding.quantity,
            "avg_cost": holding.purchase_price,
            "current_price": holding.purchase_price,
            "investment": holding.purchase_price * holding.quantity,
            "current_value": holding.purchase_price * holding.quantity,
            "profit_loss": 0,
            "profit_loss_percent": 0
        }
        
        holdings.append(new_holding)
        
        # Add transaction
        transactions.append({
            "id": str(uuid.uuid4()),
            "date": holding.purchase_date,
            "type": "BUY",
            "symbol": holding.symbol,
            "quantity": holding.quantity,
            "price": holding.purchase_price,
            "amount": holding.purchase_price * holding.quantity,
            "status": "COMPLETED"
        })
        
        return {"message": "Holding added successfully"}
    except Exception as e:
        logger.error(f"Error adding holding: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/transactions")
async def get_transactions():
    """Get transaction history"""
    try:
        # Add some mock transactions if empty
        if not transactions:
            for holding in holdings:
                transactions.append({
                    "id": str(uuid.uuid4()),
                    "date": (datetime.now() - timedelta(days=random.randint(1, 90))).isoformat(),
                    "type": "BUY",
                    "symbol": holding["symbol"],
                    "quantity": holding["quantity"],
                    "price": holding["avg_cost"],
                    "amount": holding["investment"],
                    "status": "COMPLETED"
                })
        
        return {"transactions": sorted(transactions, key=lambda x: x["date"], reverse=True)}
    except Exception as e:
        logger.error(f"Error getting transactions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/watchlist")
async def get_watchlist():
    """Get watchlist"""
    try:
        # Add some default items if empty
        if not watchlist:
            default_symbols = ["RELIANCE", "HDFCBANK", "ICICIBANK", "WIPRO", "BHARTIARTL"]
            for symbol in default_symbols:
                base_price = random.uniform(500, 3000)
                watchlist.append({
                    "symbol": symbol,
                    "company_name": f"{symbol} Limited",
                    "current_price": base_price,
                    "change_percent": random.uniform(-3, 3),
                    "volume": random.randint(1000000, 10000000),
                    "year_high": base_price * 1.2,
                    "year_low": base_price * 0.8
                })
        
        return {"watchlist": watchlist}
    except Exception as e:
        logger.error(f"Error getting watchlist: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/watchlist")
async def add_to_watchlist(item: AddWatchlist):
    """Add stock to watchlist"""
    try:
        base_price = random.uniform(500, 3000)
        new_item = {
            "symbol": item.symbol.upper(),
            "company_name": f"{item.symbol} Limited",
            "current_price": base_price,
            "change_percent": random.uniform(-3, 3),
            "volume": random.randint(1000000, 10000000),
            "year_high": base_price * 1.2,
            "year_low": base_price * 0.8,
            "notes": item.notes
        }
        
        watchlist.append(new_item)
        return {"message": "Added to watchlist"}
    except Exception as e:
        logger.error(f"Error adding to watchlist: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/watchlist/{symbol}")
async def remove_from_watchlist(symbol: str):
    """Remove stock from watchlist"""
    try:
        global watchlist
        watchlist = [w for w in watchlist if w["symbol"] != symbol.upper()]
        return {"message": "Removed from watchlist"}
    except Exception as e:
        logger.error(f"Error removing from watchlist: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/performance")
async def get_portfolio_performance():
    """Get portfolio performance data"""
    try:
        # Generate mock performance data
        days = 30
        dates = []
        values = []
        investments = []
        
        base_value = sum(h["investment"] for h in holdings)
        base_investment = base_value
        
        for i in range(days):
            date = (datetime.now() - timedelta(days=days-i-1)).date().isoformat()
            dates.append(date)
            
            # Simulate portfolio value changes
            daily_change = random.uniform(-0.02, 0.03)
            base_value = base_value * (1 + daily_change)
            values.append(base_value)
            
            # Investment remains same (no new investments in this mock)
            investments.append(base_investment)
        
        return {
            "dates": dates,
            "values": values,
            "investments": investments,
            "metrics": {
                "cagr": random.uniform(10, 25),
                "sharpe_ratio": random.uniform(0.8, 2.0),
                "max_drawdown": random.uniform(5, 15),
                "win_rate": random.uniform(55, 75)
            }
        }
    except Exception as e:
        logger.error(f"Error getting performance: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/allocation")
async def get_portfolio_allocation():
    """Get portfolio allocation"""
    try:
        # Stock allocation
        stocks = []
        for holding in holdings:
            stocks.append({
                "symbol": holding["symbol"],
                "value": holding["current_value"],
                "percentage": (holding["current_value"] / sum(h["current_value"] for h in holdings) * 100)
            })
        
        # Sector allocation (mock)
        sectors = {
            "Technology": 45,
            "Banking": 25,
            "Pharma": 15,
            "Auto": 10,
            "Others": 5
        }
        
        return {
            "stocks": sorted(stocks, key=lambda x: x["value"], reverse=True),
            "sectors": sectors
        }
    except Exception as e:
        logger.error(f"Error getting allocation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/ai-recommendations")
async def get_portfolio_recommendations():
    """Get AI recommendations for portfolio"""
    try:
        return {
            "overall_assessment": "Your portfolio shows good diversification with a healthy mix of large-cap stocks. Consider adding some mid-cap stocks for better growth potential.",
            "risk_score": 6.5,
            "recommendations": [
                {
                    "symbol": "HDFC",
                    "action": "BUY",
                    "reason": "Banking sector exposure is low, HDFC shows strong fundamentals"
                },
                {
                    "symbol": "TCS",
                    "action": "HOLD",
                    "reason": "Already have good exposure, stock performing well"
                },
                {
                    "symbol": "COAL",
                    "action": "AVOID",
                    "reason": "Sector facing headwinds, ESG concerns"
                }
            ],
            "rebalancing_suggestions": [
                "Consider reducing IT sector exposure from 70% to 50%",
                "Add banking stocks to improve sector diversification",
                "Look for defensive stocks like FMCG for stability"
            ]
        }
    except Exception as e:
        logger.error(f"Error getting recommendations: {e}")
        raise HTTPException(status_code=500, detail=str(e))