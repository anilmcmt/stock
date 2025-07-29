"""
Auto Trading Router
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

# Pydantic models for auto-trading
class AutoTradingConfig(BaseModel):
    max_position_size: int = 100000
    max_open_positions: int = 5
    stop_loss_percent: float = 2.0
    take_profit_percent: float = 3.0
    trailing_stop_percent: float = 1.0

class AutoTradingStart(BaseModel):
    strategies: List[str]

class AutoTradingStatus(BaseModel):
    is_active: bool
    active_strategies: List[str]
    total_trades: int
    win_rate: float
    total_pl: float
    performance_data: Dict[str, Any]

# In-memory storage (replace with database in production)
auto_trading_config = AutoTradingConfig()
auto_trading_status = AutoTradingStatus(
    is_active=False,
    active_strategies=[],
    total_trades=0,
    win_rate=0.0,
    total_pl=0.0,
    performance_data={"timestamps": [], "pnl_values": []}
)

@router.post("/config")
async def update_auto_trading_config(config: AutoTradingConfig):
    """Update auto-trading configuration"""
    global auto_trading_config
    auto_trading_config = config
    logger.info(f"Auto-trading config updated: {config.dict()}")
    return {"status": "success", "message": "Configuration updated"}

@router.get("/config")
async def get_auto_trading_config():
    """Get current auto-trading configuration"""
    return auto_trading_config

@router.post("/start")
async def start_auto_trading(request: AutoTradingStart):
    """Start auto-trading with specified strategies"""
    global auto_trading_status
    
    if auto_trading_status.is_active:
        raise HTTPException(status_code=400, detail="Auto-trading is already active")
    
    auto_trading_status.is_active = True
    auto_trading_status.active_strategies = request.strategies
    
    logger.info(f"Auto-trading started with strategies: {request.strategies}")
    
    return {
        "status": "success",
        "message": "Auto-trading started",
        "active_strategies": request.strategies
    }

@router.post("/stop")
async def stop_auto_trading():
    """Stop auto-trading"""
    global auto_trading_status
    
    if not auto_trading_status.is_active:
        raise HTTPException(status_code=400, detail="Auto-trading is not active")
    
    auto_trading_status.is_active = False
    auto_trading_status.active_strategies = []
    
    logger.info("Auto-trading stopped")
    
    return {"status": "success", "message": "Auto-trading stopped"}

@router.get("/status")
async def get_auto_trading_status():
    """Get auto-trading status"""
    return auto_trading_status

@router.get("/strategies")
async def get_available_strategies():
    """Get list of available trading strategies"""
    return {
        "strategies": [
            {
                "id": "momentum",
                "name": "Momentum Trading",
                "description": "Trade stocks showing strong momentum based on technical indicators",
                "risk_level": "medium"
            },
            {
                "id": "mean_reversion",
                "name": "Mean Reversion",
                "description": "Trade oversold/overbought stocks expecting price reversion",
                "risk_level": "low"
            },
            {
                "id": "breakout",
                "name": "Breakout Trading",
                "description": "Trade stocks breaking key support/resistance levels",
                "risk_level": "high"
            },
            {
                "id": "ai_powered",
                "name": "AI-Powered Trading",
                "description": "Use AI recommendations for automated trading decisions",
                "risk_level": "medium"
            }
        ]
    }