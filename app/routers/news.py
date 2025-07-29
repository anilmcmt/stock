"""
Market News Router
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from pydantic import BaseModel
import logging
import random

logger = logging.getLogger(__name__)

router = APIRouter()

class NewsAlert(BaseModel):
    keywords: str

class NewsArticle(BaseModel):
    id: str
    title: str
    summary: str
    content: str
    source: str
    published_at: datetime
    url: str
    image_url: Optional[str]
    sentiment: str
    stocks: List[str]
    ai_summary: Optional[str]
    impact: str

@router.get("")
async def get_news(
    category: str = Query("all", description="News category"),
    sentiment: str = Query("all", description="Sentiment filter"),
    search: str = Query("", description="Search query"),
    sources: str = Query("", description="Comma-separated sources"),
    page: int = Query(1, ge=1)
):
    """Get market news with filters"""
    try:
        # Mock news data
        articles = []
        sentiments = ["positive", "negative", "neutral"]
        categories_list = ["market", "company", "economy", "global", "ipo", "analysis"]
        sources_list = ["Economic Times", "Moneycontrol", "Business Standard", "Livemint", "Reuters India"]
        
        for i in range(10):
            article_sentiment = random.choice(sentiments)
            if sentiment != "all" and sentiment != article_sentiment:
                continue
                
            article = {
                "id": f"news_{page}_{i}",
                "title": f"Stock Market {random.choice(['Surges', 'Dips', 'Consolidates', 'Rallies'])} as {random.choice(['Tech', 'Banking', 'Auto', 'Pharma'])} Stocks {random.choice(['Lead', 'Lag', 'Shine', 'Struggle'])}",
                "summary": f"Indian equity markets showed {random.choice(['strength', 'weakness', 'volatility'])} today as investors {random.choice(['bought', 'sold', 'held'])} positions.",
                "source": random.choice(sources_list),
                "published_at": (datetime.utcnow() - timedelta(hours=i)).isoformat(),
                "sentiment": article_sentiment,
                "stocks": random.sample(["TCS", "INFY", "RELIANCE", "HDFC", "ICICIBANK"], k=2),
                "image_url": f"https://via.placeholder.com/300x200?text=News{i}"
            }
            
            if not search or search.lower() in article["title"].lower():
                articles.append(article)
        
        return {
            "articles": articles,
            "has_more": page < 5,
            "total": len(articles),
            "page": page
        }
    except Exception as e:
        logger.error(f"Error fetching news: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/trending")
async def get_trending_stocks():
    """Get stocks trending in news"""
    try:
        trending = []
        stocks = ["TCS", "INFY", "RELIANCE", "HDFC", "ICICIBANK", "WIPRO", "BHARTIARTL", "SBIN", "AXISBANK", "LT"]
        sentiments = ["positive", "negative", "neutral"]
        
        for i, stock in enumerate(stocks[:5]):
            trending.append({
                "symbol": stock,
                "mentions": random.randint(10, 100),
                "sentiment": random.choice(sentiments),
                "change_24h": random.uniform(-5, 5)
            })
        
        return {
            "trending": sorted(trending, key=lambda x: x["mentions"], reverse=True)
        }
    except Exception as e:
        logger.error(f"Error getting trending stocks: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sentiment")
async def get_market_sentiment():
    """Get overall market sentiment from news"""
    try:
        total = 100
        bullish = random.randint(30, 60)
        bearish = random.randint(20, 40)
        neutral = total - bullish - bearish
        
        return {
            "bullish": bullish,
            "bearish": bearish,
            "neutral": neutral,
            "last_updated": datetime.utcnow().isoformat(),
            "sources_analyzed": 15,
            "articles_analyzed": 250
        }
    except Exception as e:
        logger.error(f"Error calculating sentiment: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{news_id}")
async def get_news_detail(news_id: str):
    """Get detailed news article"""
    try:
        return {
            "id": news_id,
            "title": "Major Rally in Indian Stock Markets as Tech Stocks Surge",
            "content": """
                Indian equity markets witnessed a strong rally today, with the Nifty 50 index climbing 1.5% to close at 19,750 points. 
                The surge was led by technology stocks, which gained over 3% on average.
                
                TCS and Infosys were among the top gainers, rising 3.5% and 3.2% respectively. The rally was supported by positive 
                global cues and strong quarterly earnings from major IT companies.
                
                Market experts believe the momentum could continue if global markets remain stable and domestic economic indicators 
                show improvement. However, they advise caution due to ongoing geopolitical tensions.
            """,
            "summary": "Indian markets rally with tech stocks leading the gains",
            "source": "Economic Times",
            "author": "Market Desk",
            "published_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat(),
            "url": "https://example.com/news/" + news_id,
            "image_url": "https://via.placeholder.com/800x400?text=Market+News",
            "sentiment": "positive",
            "stocks": ["TCS", "INFY", "NIFTY50"],
            "tags": ["market", "technology", "earnings"],
            "ai_summary": "Tech stocks drive market rally with strong earnings; experts optimistic but advise caution",
            "impact": "high",
            "related_articles": [
                {
                    "id": "news_related_1",
                    "title": "IT Sector Earnings Beat Estimates",
                    "published_at": (datetime.utcnow() - timedelta(hours=2)).isoformat()
                }
            ]
        }
    except Exception as e:
        logger.error(f"Error getting news detail: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/alerts")
async def create_news_alert(alert: NewsAlert):
    """Create news alert for keywords"""
    try:
        alert_id = f"alert_{datetime.utcnow().timestamp()}"
        return {
            "id": alert_id,
            "keywords": alert.keywords,
            "created_at": datetime.utcnow().isoformat(),
            "status": "active"
        }
    except Exception as e:
        logger.error(f"Error creating alert: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/alerts")
async def get_news_alerts():
    """Get active news alerts"""
    try:
        return {
            "alerts": [
                {
                    "id": "alert_1",
                    "keywords": "TCS, Infosys",
                    "created_at": datetime.utcnow().isoformat(),
                    "status": "active",
                    "matches_today": 5
                }
            ]
        }
    except Exception as e:
        logger.error(f"Error getting alerts: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/alerts/{alert_id}")
async def delete_news_alert(alert_id: str):
    """Delete news alert"""
    try:
        return {"message": "Alert deleted successfully"}
    except Exception as e:
        logger.error(f"Error deleting alert: {e}")
        raise HTTPException(status_code=500, detail=str(e))