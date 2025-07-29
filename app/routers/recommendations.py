"""
AI Recommendations Router
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging
import random

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/ai-recommendations")
async def get_ai_recommendations(
    risk_profile: str = Query("moderate", description="Risk profile: conservative, moderate, aggressive"),
    investment_horizon: str = Query("medium", description="Investment horizon: short, medium, long"),
    sector_preference: str = Query("all", description="Sector preference"),
    investment_amount: float = Query(100000, description="Investment amount")
):
    """Get AI-powered stock recommendations"""
    try:
        # Mock recommendations based on parameters
        recommendations = []
        
        # Define stocks based on risk profile
        if risk_profile == "conservative":
            stock_pool = [
                {"symbol": "TCS", "name": "Tata Consultancy Services", "sector": "Technology", "risk": "Low"},
                {"symbol": "HDFCBANK", "name": "HDFC Bank", "sector": "Banking", "risk": "Low"},
                {"symbol": "INFY", "name": "Infosys", "sector": "Technology", "risk": "Low"},
                {"symbol": "NESTLEIND", "name": "Nestle India", "sector": "FMCG", "risk": "Low"},
                {"symbol": "HINDUNILVR", "name": "Hindustan Unilever", "sector": "FMCG", "risk": "Low"}
            ]
        elif risk_profile == "aggressive":
            stock_pool = [
                {"symbol": "ADANIENT", "name": "Adani Enterprises", "sector": "Conglomerate", "risk": "High"},
                {"symbol": "TATAMOTORS", "name": "Tata Motors", "sector": "Auto", "risk": "High"},
                {"symbol": "ZOMATO", "name": "Zomato", "sector": "Technology", "risk": "High"},
                {"symbol": "PAYTM", "name": "Paytm", "sector": "Fintech", "risk": "High"},
                {"symbol": "NYKAA", "name": "Nykaa", "sector": "E-commerce", "risk": "High"}
            ]
        else:  # moderate
            stock_pool = [
                {"symbol": "RELIANCE", "name": "Reliance Industries", "sector": "Energy", "risk": "Medium"},
                {"symbol": "ICICIBANK", "name": "ICICI Bank", "sector": "Banking", "risk": "Medium"},
                {"symbol": "WIPRO", "name": "Wipro", "sector": "Technology", "risk": "Medium"},
                {"symbol": "BHARTIARTL", "name": "Bharti Airtel", "sector": "Telecom", "risk": "Medium"},
                {"symbol": "SBIN", "name": "State Bank of India", "sector": "Banking", "risk": "Medium"}
            ]
        
        # Filter by sector if specified
        if sector_preference != "all":
            stock_pool = [s for s in stock_pool if s["sector"].lower() == sector_preference.lower()]
            if not stock_pool:
                stock_pool = [
                    {"symbol": "TCS", "name": "Tata Consultancy Services", "sector": "Technology", "risk": "Low"},
                    {"symbol": "RELIANCE", "name": "Reliance Industries", "sector": "Energy", "risk": "Medium"}
                ]
        
        # Generate recommendations
        for i, stock in enumerate(stock_pool[:5]):
            current_price = random.uniform(500, 5000)
            target_price = current_price * random.uniform(1.05, 1.25)
            
            recommendation = {
                "rank": i + 1,
                "symbol": stock["symbol"],
                "company_name": stock["name"],
                "sector": stock["sector"],
                "current_price": round(current_price, 2),
                "target_price": round(target_price, 2),
                "expected_return": round((target_price - current_price) / current_price * 100, 2),
                "risk_level": stock["risk"],
                "confidence_score": random.randint(70, 95),
                "recommendation_type": random.choice(["STRONG BUY", "BUY", "BUY"]),
                "allocation_percent": 20,  # Equal allocation
                "investment_amount": investment_amount * 0.2,
                "ai_insights": {
                    "strengths": [
                        f"Strong fundamentals with consistent growth",
                        f"Leading player in {stock['sector']} sector",
                        f"Good management and corporate governance"
                    ],
                    "risks": [
                        "Market volatility could impact short-term performance",
                        "Sector-specific challenges may affect growth"
                    ],
                    "catalysts": [
                        "Upcoming quarterly results expected to be strong",
                        "New product launches/expansion plans",
                        "Favorable industry trends"
                    ]
                },
                "technical_signals": {
                    "rsi": random.randint(40, 70),
                    "macd": random.choice(["Bullish", "Neutral", "Bullish"]),
                    "moving_average": "Above 50 DMA",
                    "support": round(current_price * 0.95, 2),
                    "resistance": round(current_price * 1.05, 2)
                }
            }
            recommendations.append(recommendation)
        
        # Calculate portfolio metrics
        total_expected_return = sum(r["expected_return"] * r["allocation_percent"] / 100 for r in recommendations)
        
        return {
            "recommendations": recommendations,
            "portfolio_metrics": {
                "total_investment": investment_amount,
                "expected_portfolio_return": round(total_expected_return, 2),
                "risk_profile": risk_profile,
                "investment_horizon": investment_horizon,
                "diversification_score": 85,
                "recommendations_generated_at": datetime.utcnow().isoformat()
            },
            "market_analysis": {
                "market_sentiment": "Bullish" if random.random() > 0.5 else "Neutral",
                "key_trends": [
                    "Technology sector showing strong growth momentum",
                    "Banking sector recovering post regulatory changes",
                    "Consumer goods seeing increased demand"
                ],
                "risk_factors": [
                    "Global market volatility",
                    "Interest rate changes",
                    "Geopolitical tensions"
                ]
            }
        }
        
    except Exception as e:
        logger.error(f"Error generating recommendations: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/save-recommendations")
async def save_recommendations(recommendations: Dict[str, Any]):
    """Save recommendations to user's profile"""
    try:
        # In production, this would save to database
        return {
            "success": True,
            "message": "Recommendations saved successfully",
            "recommendation_id": f"REC{datetime.now().strftime('%Y%m%d%H%M%S')}"
        }
    except Exception as e:
        logger.error(f"Error saving recommendations: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/recommendation-history")
async def get_recommendation_history():
    """Get user's recommendation history"""
    try:
        # Mock history data
        history = []
        for i in range(5):
            date = datetime.now()
            date = date.replace(day=max(1, date.day - i * 5))
            
            history.append({
                "id": f"REC2024{i:04d}",
                "date": date.isoformat(),
                "risk_profile": random.choice(["conservative", "moderate", "aggressive"]),
                "recommendations_count": random.randint(3, 5),
                "average_return": round(random.uniform(-5, 25), 2),
                "status": "Active" if i < 2 else "Completed"
            })
        
        return {"history": history}
        
    except Exception as e:
        logger.error(f"Error getting recommendation history: {e}")
        raise HTTPException(status_code=500, detail=str(e))