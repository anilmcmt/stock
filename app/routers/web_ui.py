"""
Web UI router for serving HTML pages
"""

from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from ..database.database import get_db
from ..services.stock_service import StockService

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Render home page"""
    return templates.TemplateResponse("index.html", {
        "request": request,
        "title": "Indian Stocks Expert - Dashboard"
    })

@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Render dashboard page"""
    # Mock data for now - will be replaced with actual API calls
    market_overview = {
        "market_status": "OPEN",
        "market_sentiment": "BULLISH",
        "indices": {
            "NIFTY 50": {"value": 19750.25, "change": 125.50, "change_percent": 0.64},
            "SENSEX": {"value": 65982.45, "change": 412.30, "change_percent": 0.63},
            "BANK NIFTY": {"value": 44325.60, "change": 225.80, "change_percent": 0.51}
        },
        "top_gainers": [
            {"symbol": "TCS", "company_name": "Tata Consultancy Services", "current_price": 3650.50, "day_change_percent": 3.25, "volume": 2500000},
            {"symbol": "INFY", "company_name": "Infosys", "current_price": 1425.30, "day_change_percent": 2.85, "volume": 3200000},
            {"symbol": "HDFC", "company_name": "HDFC Bank", "current_price": 1680.45, "day_change_percent": 2.45, "volume": 4100000},
            {"symbol": "WIPRO", "company_name": "Wipro", "current_price": 425.60, "day_change_percent": 2.15, "volume": 1800000},
            {"symbol": "ICICIBANK", "company_name": "ICICI Bank", "current_price": 985.30, "day_change_percent": 1.95, "volume": 5200000}
        ],
        "top_losers": [
            {"symbol": "TATAMOTORS", "company_name": "Tata Motors", "current_price": 625.40, "day_change_percent": -2.85, "volume": 3500000},
            {"symbol": "COALINDIA", "company_name": "Coal India", "current_price": 235.60, "day_change_percent": -2.45, "volume": 2100000},
            {"symbol": "BPCL", "company_name": "BPCL", "current_price": 385.20, "day_change_percent": -2.15, "volume": 1900000},
            {"symbol": "GAIL", "company_name": "GAIL", "current_price": 125.80, "day_change_percent": -1.95, "volume": 2800000},
            {"symbol": "NTPC", "company_name": "NTPC", "current_price": 195.45, "day_change_percent": -1.75, "volume": 4200000}
        ],
        "most_active": [
            {"symbol": "RELIANCE", "company_name": "Reliance Industries", "current_price": 2485.60, "day_change_percent": 0.85, "volume": 8500000},
            {"symbol": "TCS", "company_name": "Tata Consultancy Services", "current_price": 3650.50, "day_change_percent": 3.25, "volume": 2500000},
            {"symbol": "HDFCBANK", "company_name": "HDFC Bank", "current_price": 1680.45, "day_change_percent": 2.45, "volume": 4100000},
            {"symbol": "INFY", "company_name": "Infosys", "current_price": 1425.30, "day_change_percent": 2.85, "volume": 3200000},
            {"symbol": "ICICIBANK", "company_name": "ICICI Bank", "current_price": 985.30, "day_change_percent": 1.95, "volume": 5200000}
        ]
    }
    
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "title": "Market Dashboard",
        "market_data": market_overview
    })

@router.get("/stocks", response_class=HTMLResponse)
async def stocks_page(request: Request, symbol: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    """Render stocks analysis page"""
    stock_data = None
    if symbol:
        stock_service = StockService(db)
        stock_data = await stock_service.get_stock_info(symbol.upper(), "NSE")
    
    return templates.TemplateResponse("stocks.html", {
        "request": request,
        "title": "Stock Analysis",
        "symbol": symbol,
        "stock_data": stock_data
    })

@router.get("/recommendations", response_class=HTMLResponse)
async def recommendations_page(request: Request):
    """Render recommendations page"""
    return templates.TemplateResponse("recommendations.html", {
        "request": request,
        "title": "AI Recommendations"
    })

@router.get("/technical", response_class=HTMLResponse)
async def technical_page(request: Request):
    """Render technical analysis page"""
    return templates.TemplateResponse("technical.html", {
        "request": request,
        "title": "Technical Analysis"
    })

@router.get("/portfolio", response_class=HTMLResponse)
async def portfolio_page(request: Request):
    """Render portfolio page"""
    return templates.TemplateResponse("portfolio.html", {
        "request": request,
        "title": "Portfolio Management"
    })

@router.get("/trading", response_class=HTMLResponse)
async def trading_page(request: Request):
    """Render live trading page"""
    return templates.TemplateResponse("trading.html", {
        "request": request,
        "title": "Live Trading"
    })

@router.get("/news", response_class=HTMLResponse)
async def news_page(request: Request):
    """Render news page"""
    return templates.TemplateResponse("news.html", {
        "request": request,
        "title": "Market News"
    })

@router.get("/chat", response_class=HTMLResponse)
async def chat_page(request: Request):
    """Render AI chat page"""
    return templates.TemplateResponse("chat.html", {
        "request": request,
        "title": "AI Assistant"
    })

@router.get("/companydekho", response_class=HTMLResponse)
async def companydekho_page(request: Request):
    """
    Render CompanyDekho page - Educational stock analysis platform

    IMPORTANT: This is an educational platform only.
    - NOT SEBI registered
    - NO investment advice
    - NO buy/sell recommendations
    - For learning purposes only
    """
    return templates.TemplateResponse("companydekho.html", {
        "request": request,
        "title": "CompanyDekho - Educational Stock Analysis"
    })