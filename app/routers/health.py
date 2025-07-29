"""
Health check endpoints
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
import asyncio
from datetime import datetime
from typing import Dict, Any

from ..database.database import get_db, db_manager
from ..core.simple_config import settings
from ..services.market_data_service import MarketDataService

router = APIRouter()

@router.get("/", response_model=Dict[str, Any])
async def health_check():
    """
    Basic health check endpoint
    """
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT
    }

@router.get("/detailed", response_model=Dict[str, Any])
async def detailed_health_check(db: AsyncSession = Depends(get_db)):
    """
    Detailed health check with dependency status
    """
    health_status = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT,
        "components": {}
    }
    
    # Check database
    try:
        db_healthy = await db_manager.health_check()
        db_info = await db_manager.get_connection_info()
        
        health_status["components"]["database"] = {
            "status": "healthy" if db_healthy else "unhealthy",
            "details": db_info
        }
    except Exception as e:
        health_status["components"]["database"] = {
            "status": "unhealthy",
            "error": str(e)
        }
    
    # Check market data service
    try:
        market_service = MarketDataService()
        market_status = await market_service.health_check()
        
        health_status["components"]["market_data"] = {
            "status": "healthy" if market_status["status"] == "ok" else "unhealthy",
            "details": market_status
        }
    except Exception as e:
        health_status["components"]["market_data"] = {
            "status": "unhealthy",
            "error": str(e)
        }
    
    # Check Azure OpenAI
    try:
        # Simple test to check if Azure OpenAI is accessible
        health_status["components"]["azure_openai"] = {
            "status": "configured" if settings.AZURE_OPENAI_API_KEY else "not_configured",
            "endpoint": settings.AZURE_OPENAI_ENDPOINT if settings.AZURE_OPENAI_API_KEY else None
        }
    except Exception as e:
        health_status["components"]["azure_openai"] = {
            "status": "unhealthy",
            "error": str(e)
        }
    
    # Overall status
    unhealthy_components = [
        comp for comp, status in health_status["components"].items() 
        if status["status"] == "unhealthy"
    ]
    
    if unhealthy_components:
        health_status["status"] = "degraded"
        health_status["unhealthy_components"] = unhealthy_components
    
    return health_status

@router.get("/readiness")
async def readiness_check():
    """
    Kubernetes readiness probe
    """
    try:
        # Quick database check
        db_healthy = await db_manager.health_check()
        
        if db_healthy:
            return {"status": "ready"}
        else:
            return {"status": "not_ready", "reason": "database_unavailable"}
    
    except Exception as e:
        return {"status": "not_ready", "reason": str(e)}

@router.get("/liveness")
async def liveness_check():
    """
    Kubernetes liveness probe
    """
    return {"status": "alive", "timestamp": datetime.utcnow().isoformat()}