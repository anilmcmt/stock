"""
Risk Analysis Router
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from pydantic import BaseModel
import logging
import random
import math

logger = logging.getLogger(__name__)

router = APIRouter()

class RiskParameters(BaseModel):
    portfolio_value: float
    risk_tolerance: str  # conservative, moderate, aggressive
    investment_horizon: int  # years
    monthly_investment: Optional[float] = 0

class StopLossSettings(BaseModel):
    symbol: str
    stop_loss_percentage: float
    trailing_stop: bool = False

@router.get("/portfolio")
async def get_portfolio_risk_analysis():
    """Get comprehensive risk analysis for portfolio"""
    try:
        # Mock portfolio data
        portfolio_value = 500000
        
        return {
            "summary": {
                "overall_risk_score": 6.5,
                "risk_level": "Moderate",
                "value_at_risk_95": portfolio_value * 0.05,  # 5% VaR
                "value_at_risk_99": portfolio_value * 0.08,  # 8% VaR
                "expected_shortfall": portfolio_value * 0.10,
                "max_drawdown": 12.5,
                "sharpe_ratio": 1.45,
                "sortino_ratio": 1.82,
                "beta": 0.95
            },
            "risk_metrics": {
                "volatility": {
                    "daily": 1.2,
                    "weekly": 2.8,
                    "monthly": 5.6,
                    "annual": 18.5
                },
                "correlation": {
                    "with_nifty": 0.85,
                    "with_sensex": 0.87
                },
                "concentration_risk": {
                    "top_holding_percent": 25.5,
                    "top_3_holdings_percent": 55.2,
                    "herfindahl_index": 0.15
                }
            },
            "sector_risk": {
                "IT": {"exposure": 35, "risk": "Medium", "beta": 1.1},
                "Banking": {"exposure": 25, "risk": "High", "beta": 1.3},
                "Pharma": {"exposure": 15, "risk": "Low", "beta": 0.8},
                "Auto": {"exposure": 15, "risk": "Medium", "beta": 1.2},
                "FMCG": {"exposure": 10, "risk": "Low", "beta": 0.7}
            },
            "recommendations": [
                "Reduce IT sector exposure to manage concentration risk",
                "Add defensive stocks to reduce portfolio volatility",
                "Consider adding gold ETF for better diversification",
                "Implement stop-loss orders for high-beta stocks"
            ]
        }
    except Exception as e:
        logger.error(f"Error in portfolio risk analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stock/{symbol}")
async def get_stock_risk_analysis(symbol: str):
    """Get risk analysis for individual stock"""
    try:
        # Generate mock risk data
        base_price = random.uniform(500, 5000)
        
        return {
            "symbol": symbol.upper(),
            "risk_metrics": {
                "volatility": {
                    "daily": random.uniform(1.5, 3.5),
                    "weekly": random.uniform(3.5, 7.5),
                    "monthly": random.uniform(7, 15),
                    "annual": random.uniform(20, 40)
                },
                "beta": random.uniform(0.8, 1.5),
                "alpha": random.uniform(-0.05, 0.10),
                "standard_deviation": random.uniform(15, 35),
                "downside_deviation": random.uniform(10, 25),
                "maximum_drawdown": random.uniform(10, 30),
                "recovery_time": random.randint(30, 180)
            },
            "price_risk": {
                "support_levels": [
                    base_price * 0.95,
                    base_price * 0.92,
                    base_price * 0.88
                ],
                "resistance_levels": [
                    base_price * 1.05,
                    base_price * 1.08,
                    base_price * 1.12
                ],
                "stop_loss_recommendation": base_price * 0.95,
                "risk_reward_ratio": 2.5
            },
            "fundamental_risk": {
                "debt_to_equity": random.uniform(0.2, 1.5),
                "current_ratio": random.uniform(1.0, 2.5),
                "interest_coverage": random.uniform(2, 10),
                "promoter_holding": random.uniform(40, 75),
                "institutional_holding": random.uniform(10, 40)
            },
            "market_risk": {
                "sector_correlation": random.uniform(0.6, 0.9),
                "market_correlation": random.uniform(0.5, 0.95),
                "foreign_exposure": random.uniform(0, 50),
                "currency_risk": "Medium" if random.uniform(0, 50) > 25 else "Low"
            },
            "risk_score": random.uniform(4, 8),
            "risk_rating": random.choice(["Low", "Medium", "High"]),
            "suitable_for": random.choice(["Conservative", "Moderate", "Aggressive"]) + " investors"
        }
    except Exception as e:
        logger.error(f"Error in stock risk analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/calculate")
async def calculate_risk_metrics(params: RiskParameters):
    """Calculate risk metrics based on user parameters"""
    try:
        # Risk tolerance multipliers
        risk_multipliers = {
            "conservative": 0.7,
            "moderate": 1.0,
            "aggressive": 1.3
        }
        
        multiplier = risk_multipliers.get(params.risk_tolerance.lower(), 1.0)
        
        # Calculate recommended allocation
        equity_allocation = min(100, (100 - params.investment_horizon * 2) * multiplier)
        debt_allocation = 100 - equity_allocation
        
        # Calculate risk metrics
        expected_return = (equity_allocation * 0.12 + debt_allocation * 0.07) / 100
        expected_volatility = (equity_allocation * 0.20) / 100
        
        # Calculate future value
        future_value = params.portfolio_value * math.pow(1 + expected_return, params.investment_horizon)
        if params.monthly_investment > 0:
            # Add SIP calculations
            monthly_return = expected_return / 12
            months = params.investment_horizon * 12
            sip_future_value = params.monthly_investment * ((math.pow(1 + monthly_return, months) - 1) / monthly_return)
            future_value += sip_future_value
        
        return {
            "recommended_allocation": {
                "equity": equity_allocation,
                "debt": debt_allocation,
                "large_cap": equity_allocation * 0.5,
                "mid_cap": equity_allocation * 0.3,
                "small_cap": equity_allocation * 0.2
            },
            "expected_metrics": {
                "annual_return": expected_return * 100,
                "annual_volatility": expected_volatility * 100,
                "sharpe_ratio": expected_return / expected_volatility if expected_volatility > 0 else 0,
                "max_expected_loss_95": params.portfolio_value * expected_volatility * 1.65,
                "max_expected_loss_99": params.portfolio_value * expected_volatility * 2.33
            },
            "projections": {
                "future_value": future_value,
                "total_investment": params.portfolio_value + (params.monthly_investment * params.investment_horizon * 12),
                "expected_gains": future_value - (params.portfolio_value + params.monthly_investment * params.investment_horizon * 12),
                "cagr": (math.pow(future_value / params.portfolio_value, 1 / params.investment_horizon) - 1) * 100
            },
            "risk_warnings": [
                "Past performance doesn't guarantee future returns",
                "Market volatility can impact short-term performance",
                "Consider reviewing allocation annually"
            ]
        }
    except Exception as e:
        logger.error(f"Error calculating risk metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/var")
async def calculate_value_at_risk(
    portfolio_value: float = Query(..., description="Portfolio value"),
    confidence_level: float = Query(95, description="Confidence level (95 or 99)"),
    time_horizon: int = Query(1, description="Time horizon in days")
):
    """Calculate Value at Risk (VaR) for portfolio"""
    try:
        # Mock historical returns for VaR calculation
        volatility = random.uniform(0.015, 0.025)  # Daily volatility
        
        # Calculate VaR using parametric method
        if confidence_level == 95:
            z_score = 1.65
        elif confidence_level == 99:
            z_score = 2.33
        else:
            z_score = 1.65  # Default to 95%
        
        # Adjust for time horizon
        time_factor = math.sqrt(time_horizon)
        
        var_amount = portfolio_value * z_score * volatility * time_factor
        var_percentage = (var_amount / portfolio_value) * 100
        
        # Calculate expected shortfall (CVaR)
        cvar_amount = var_amount * 1.25  # Approximation
        
        return {
            "portfolio_value": portfolio_value,
            "confidence_level": confidence_level,
            "time_horizon_days": time_horizon,
            "value_at_risk": {
                "amount": var_amount,
                "percentage": var_percentage
            },
            "conditional_var": {
                "amount": cvar_amount,
                "percentage": (cvar_amount / portfolio_value) * 100
            },
            "interpretation": f"There is a {confidence_level}% probability that the portfolio will not lose more than ₹{var_amount:,.2f} over the next {time_horizon} day(s)",
            "stress_scenarios": {
                "market_crash_10": portfolio_value * 0.10,
                "market_crash_20": portfolio_value * 0.20,
                "market_crash_30": portfolio_value * 0.30
            }
        }
    except Exception as e:
        logger.error(f"Error calculating VaR: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/stop-loss")
async def set_stop_loss(settings: StopLossSettings):
    """Set stop loss for a position"""
    try:
        # Mock current price
        current_price = random.uniform(1000, 5000)
        stop_loss_price = current_price * (1 - settings.stop_loss_percentage / 100)
        
        return {
            "symbol": settings.symbol,
            "current_price": current_price,
            "stop_loss_price": stop_loss_price,
            "stop_loss_percentage": settings.stop_loss_percentage,
            "trailing_stop": settings.trailing_stop,
            "potential_loss": current_price - stop_loss_price,
            "status": "Active",
            "message": "Stop loss set successfully"
        }
    except Exception as e:
        logger.error(f"Error setting stop loss: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/alerts")
async def get_risk_alerts():
    """Get active risk alerts for portfolio"""
    try:
        return {
            "alerts": [
                {
                    "id": "risk_001",
                    "type": "concentration",
                    "severity": "high",
                    "message": "IT sector exposure exceeds 40% of portfolio",
                    "recommendation": "Consider diversifying into other sectors",
                    "timestamp": datetime.utcnow().isoformat()
                },
                {
                    "id": "risk_002",
                    "type": "volatility",
                    "severity": "medium",
                    "message": "Portfolio volatility increased by 25% this week",
                    "recommendation": "Review high-beta stocks and consider hedging",
                    "timestamp": (datetime.utcnow() - timedelta(hours=2)).isoformat()
                },
                {
                    "id": "risk_003",
                    "type": "drawdown",
                    "severity": "low",
                    "message": "INFY approaching 10% drawdown from recent high",
                    "recommendation": "Monitor closely, consider stop-loss at 12%",
                    "timestamp": (datetime.utcnow() - timedelta(hours=5)).isoformat()
                }
            ],
            "summary": {
                "total_alerts": 3,
                "high_severity": 1,
                "medium_severity": 1,
                "low_severity": 1
            }
        }
    except Exception as e:
        logger.error(f"Error getting risk alerts: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/historical-events")
async def get_historical_risk_events():
    """Get historical risk events and their impact"""
    try:
        return {
            "major_events": [
                {
                    "event": "COVID-19 Market Crash",
                    "date": "2020-03-23",
                    "market_impact": -38.5,
                    "recovery_days": 250,
                    "lessons": "Importance of emergency fund and diversification"
                },
                {
                    "event": "Demonetization",
                    "date": "2016-11-08",
                    "market_impact": -6.5,
                    "recovery_days": 45,
                    "lessons": "Policy risks can cause sudden market movements"
                },
                {
                    "event": "Global Financial Crisis",
                    "date": "2008-01-21",
                    "market_impact": -60.9,
                    "recovery_days": 580,
                    "lessons": "Systemic risks require long-term perspective"
                }
            ],
            "analysis": {
                "average_drawdown": -35.3,
                "average_recovery_days": 291,
                "max_drawdown": -60.9,
                "frequency": "Major event every 5-7 years"
            }
        }
    except Exception as e:
        logger.error(f"Error getting historical events: {e}")
        raise HTTPException(status_code=500, detail=str(e))