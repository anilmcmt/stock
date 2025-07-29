"""
Live Trading Router
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from pydantic import BaseModel
import logging
import uuid
import random

logger = logging.getLogger(__name__)

router = APIRouter()

class PlaceOrderRequest(BaseModel):
    symbol: str
    side: str  # BUY or SELL
    quantity: int
    order_type: str  # MARKET, LIMIT, SL, SL-M
    product_type: str  # CNC, MIS, BO, CO
    limit_price: Optional[float] = None
    trigger_price: Optional[float] = None
    disclosed_qty: Optional[int] = None
    validity: str = "DAY"
    target_price: Optional[float] = None
    stoploss_price: Optional[float] = None

class PriceAlert(BaseModel):
    symbol: str
    target_price: float
    condition: str  # ABOVE, BELOW, CROSSES

# Mock data storage
orders = []
positions = []
alerts = []

@router.get("/status")
async def get_trading_status():
    """Get trading account status"""
    try:
        market_hours = datetime.now().hour >= 9 and datetime.now().hour < 16
        return {
            "market_status": "OPEN" if market_hours else "CLOSED",
            "active_orders": len([o for o in orders if o["status"] == "PENDING"]),
            "today_pl": random.uniform(-5000, 10000),
            "available_balance": 500000.00,
            "used_margin": 150000.00,
            "total_positions": len(positions)
        }
    except Exception as e:
        logger.error(f"Error getting trading status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/place-order")
async def place_order(order: PlaceOrderRequest):
    """Place a new order"""
    try:
        order_id = f"ORD{uuid.uuid4().hex[:8].upper()}"
        
        new_order = {
            "order_id": order_id,
            "symbol": order.symbol,
            "side": order.side,
            "quantity": order.quantity,
            "order_type": order.order_type,
            "product_type": order.product_type,
            "price": order.limit_price or 0,
            "trigger_price": order.trigger_price,
            "status": "PENDING",
            "timestamp": datetime.utcnow(),
            "message": "Order placed successfully"
        }
        
        orders.append(new_order)
        
        # Simulate order execution for market orders
        if order.order_type == "MARKET":
            new_order["status"] = "COMPLETED"
            # Add to positions if buy order
            if order.side == "BUY":
                positions.append({
                    "symbol": order.symbol,
                    "quantity": order.quantity,
                    "avg_price": order.limit_price or random.uniform(100, 5000),
                    "product_type": order.product_type
                })
        
        return {
            "order_id": order_id,
            "status": "success",
            "message": "Order placed successfully"
        }
    except Exception as e:
        logger.error(f"Error placing order: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/orders")
async def get_orders():
    """Get all orders"""
    try:
        order_list = []
        for order in orders[-20:]:  # Last 20 orders
            order_list.append({
                "order_id": order["order_id"],
                "symbol": order["symbol"],
                "side": order["side"],
                "quantity": order["quantity"],
                "order_type": order["order_type"],
                "price": order["price"],
                "status": order["status"],
                "timestamp": order["timestamp"].isoformat()
            })
        
        return {"orders": order_list}
    except Exception as e:
        logger.error(f"Error getting orders: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/orders/{order_id}")
async def cancel_order(order_id: str):
    """Cancel an order"""
    try:
        for order in orders:
            if order["order_id"] == order_id and order["status"] == "PENDING":
                order["status"] = "CANCELLED"
                return {"message": "Order cancelled successfully"}
        
        raise HTTPException(status_code=404, detail="Order not found or already executed")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error cancelling order: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/positions")
async def get_positions():
    """Get open positions"""
    try:
        position_list = []
        for pos in positions:
            current_price = pos["avg_price"] * random.uniform(0.95, 1.05)
            pnl = (current_price - pos["avg_price"]) * pos["quantity"]
            pnl_percent = ((current_price - pos["avg_price"]) / pos["avg_price"]) * 100
            
            position_list.append({
                "symbol": pos["symbol"],
                "quantity": pos["quantity"],
                "avg_price": pos["avg_price"],
                "ltp": current_price,
                "pnl": pnl,
                "pnl_percent": pnl_percent,
                "product_type": pos["product_type"]
            })
        
        return {"positions": position_list}
    except Exception as e:
        logger.error(f"Error getting positions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/square-off/{symbol}")
async def square_off_position(symbol: str):
    """Square off a position"""
    try:
        global positions
        for i, pos in enumerate(positions):
            if pos["symbol"] == symbol:
                # Create sell order
                order_id = f"ORD{uuid.uuid4().hex[:8].upper()}"
                orders.append({
                    "order_id": order_id,
                    "symbol": symbol,
                    "side": "SELL",
                    "quantity": pos["quantity"],
                    "order_type": "MARKET",
                    "product_type": pos["product_type"],
                    "price": 0,
                    "status": "COMPLETED",
                    "timestamp": datetime.utcnow()
                })
                
                # Remove from positions
                positions.pop(i)
                
                return {"message": "Position squared off successfully", "order_id": order_id}
        
        raise HTTPException(status_code=404, detail="Position not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error squaring off position: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/market-depth/{symbol}")
async def get_market_depth(symbol: str):
    """Get market depth for a symbol"""
    try:
        # Mock market depth data
        base_price = random.uniform(100, 5000)
        buy_orders = []
        sell_orders = []
        
        for i in range(5):
            buy_orders.append({
                "price": base_price - (i + 1) * 0.5,
                "quantity": random.randint(100, 5000),
                "orders": random.randint(1, 50)
            })
            
            sell_orders.append({
                "price": base_price + (i + 1) * 0.5,
                "quantity": random.randint(100, 5000),
                "orders": random.randint(1, 50)
            })
        
        return {
            "symbol": symbol,
            "buy_orders": buy_orders,
            "sell_orders": sell_orders,
            "ltp": base_price,
            "volume": random.randint(100000, 5000000)
        }
    except Exception as e:
        logger.error(f"Error getting market depth: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/alerts")
async def create_price_alert(alert: PriceAlert):
    """Create price alert"""
    try:
        alert_id = f"ALERT{uuid.uuid4().hex[:8].upper()}"
        
        new_alert = {
            "alert_id": alert_id,
            "symbol": alert.symbol,
            "target_price": alert.target_price,
            "condition": alert.condition,
            "created_at": datetime.utcnow(),
            "triggered": False,
            "current_price": random.uniform(alert.target_price * 0.9, alert.target_price * 1.1)
        }
        
        alerts.append(new_alert)
        
        return {
            "alert_id": alert_id,
            "message": "Alert created successfully"
        }
    except Exception as e:
        logger.error(f"Error creating alert: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/alerts")
async def get_price_alerts():
    """Get all price alerts"""
    try:
        alert_list = []
        for alert in alerts:
            alert_list.append({
                "alert_id": alert["alert_id"],
                "symbol": alert["symbol"],
                "target_price": alert["target_price"],
                "current_price": alert["current_price"],
                "condition": alert["condition"],
                "triggered": alert["triggered"],
                "created_at": alert["created_at"].isoformat()
            })
        
        return {"alerts": alert_list}
    except Exception as e:
        logger.error(f"Error getting alerts: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/alerts/{alert_id}")
async def delete_price_alert(alert_id: str):
    """Delete price alert"""
    try:
        global alerts
        alerts = [a for a in alerts if a["alert_id"] != alert_id]
        return {"message": "Alert deleted successfully"}
    except Exception as e:
        logger.error(f"Error deleting alert: {e}")
        raise HTTPException(status_code=500, detail=str(e))