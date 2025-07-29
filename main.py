"""
FastAPI Indian Stocks Expert - Production Grade API
A comprehensive stock analysis and trading platform for Indian markets
"""

from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import asyncio
import logging
from contextlib import asynccontextmanager
from typing import Optional, List
import uvicorn
import json
from datetime import datetime

# Application modules
from app.core.simple_config import settings
from app.core.logging import setup_logging
from app.core.exceptions import CustomException, custom_exception_handler
from app.core.middleware import LoggingMiddleware, RateLimitMiddleware
from app.database.database import init_db, close_db
from app.routers import (
    stocks, 
    technical, news, chat, trading, 
    auto_trading, 
    portfolio, risk_analysis, 
    health, recommendations
)
from app.routers import web_ui

# Security
security = HTTPBearer()

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager for startup and shutdown events
    """
    # Startup
    logger.info("Starting Indian Stocks Expert API...")
    
    # Initialize database
    await init_db()
    
    # Start background tasks
    asyncio.create_task(background_market_monitor())
    
    logger.info("Indian Stocks Expert API started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Indian Stocks Expert API...")
    await close_db()
    logger.info("Indian Stocks Expert API shutdown complete")

# FastAPI application
app = FastAPI(
    title="Indian Stocks Expert API",
    description="🇮🇳 Comprehensive AI-powered Indian stock market analysis and trading platform",
    version="2.0.0",
    docs_url="/docs" if settings.ENVIRONMENT != "production" else None,
    redoc_url="/redoc" if settings.ENVIRONMENT != "production" else None,
    openapi_url="/openapi.json" if settings.ENVIRONMENT != "production" else None,
    lifespan=lifespan,
    contact={
        "name": "Indian Stocks Expert",
        "email": "support@indianstocksexpert.com",
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT",
    },
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

app.add_middleware(
    TrustedHostMiddleware, 
    allowed_hosts=settings.ALLOWED_HOSTS
)

app.add_middleware(LoggingMiddleware)
app.add_middleware(RateLimitMiddleware)

# Exception handlers
app.add_exception_handler(CustomException, custom_exception_handler)

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Include API routers
app.include_router(health.router, prefix="/api/v1/health", tags=["Health"])
app.include_router(stocks.router, prefix="/api/v1/stocks", tags=["Stock Analysis"])
app.include_router(auto_trading.router, prefix="/api/v1/auto-trading", tags=["Auto Trading"])
# API routers
app.include_router(technical.router, prefix="/api/v1/technical", tags=["Technical Analysis"])
app.include_router(news.router, prefix="/api/v1/news", tags=["Market News"])
app.include_router(chat.router, prefix="/api/v1/chat", tags=["AI Chat"])
app.include_router(trading.router, prefix="/api/v1/trading", tags=["Live Trading"])
app.include_router(portfolio.router, prefix="/api/v1/portfolio", tags=["Portfolio Management"])
app.include_router(risk_analysis.router, prefix="/api/v1/risk", tags=["Risk Analysis"])
app.include_router(recommendations.router, prefix="/api/v1/recommendations", tags=["Recommendations"])

# Include Web UI router (must be last to catch all routes)
app.include_router(web_ui.router, tags=["Web UI"])

@app.get("/api", response_class=JSONResponse)
async def api_root():
    """
    API Root endpoint with basic information
    """
    return {
        "message": "🇮🇳 Indian Stocks Expert API",
        "version": "2.0.0",
        "status": "active",
        "documentation": "/docs",
        "health_check": "/api/v1/health",
        "features": [
            "AI-powered stock analysis",
            "Real-time technical analysis",
            "Market news integration",
            "Live trading alerts",
            "Auto trading with Groww API",
            "Portfolio management",
            "Risk analysis",
            "AI chat assistant"
        ]
    }

@app.get("/api/v1", response_class=JSONResponse)
async def api_info():
    """
    API version information
    """
    return {
        "api_version": "v1",
        "endpoints": {
            "stocks": "/api/v1/stocks",
            "technical": "/api/v1/technical",
            "news": "/api/v1/news",
            "chat": "/api/v1/chat",
            "trading": "/api/v1/trading",
            "auto_trading": "/api/v1/auto-trading",
            "portfolio": "/api/v1/portfolio",
            "risk": "/api/v1/risk"
        },
        "authentication": "Bearer token required for protected endpoints",
        "rate_limits": {
            "default": "100 requests per minute",
            "premium": "1000 requests per minute"
        }
    }

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket client connected. Total connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        logger.info(f"WebSocket client disconnected. Total connections: {len(self.active_connections)}")

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        # Send message to all connected clients
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                # Remove dead connections
                self.active_connections.remove(connection)

manager = ConnectionManager()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates"""
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive and handle incoming messages
            data = await websocket.receive_text()
            
            # Echo back or handle specific commands
            response = {
                "type": "echo",
                "data": data,
                "timestamp": datetime.utcnow().isoformat()
            }
            await manager.send_personal_message(json.dumps(response), websocket)
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info("WebSocket client disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)

async def background_market_monitor():
    """
    Background task to monitor market conditions
    """
    while True:
        try:
            # Monitor market hours and update data
            logger.info("Running background market monitor...")
            await asyncio.sleep(60)  # Run every minute
        except Exception as e:
            logger.error(f"Background monitor error: {e}")
            await asyncio.sleep(60)

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.ENVIRONMENT == "development",
        workers=settings.WORKERS if settings.ENVIRONMENT == "production" else 1,
        access_log=True,
        log_config=None  # Use our custom logging config
    )