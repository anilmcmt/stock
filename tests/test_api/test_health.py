"""
Test health endpoints
"""

import pytest
from httpx import AsyncClient

class TestHealthEndpoints:
    """Test health check endpoints"""
    
    @pytest.mark.asyncio
    async def test_basic_health_check(self, async_client: AsyncClient):
        """Test basic health check endpoint"""
        response = await async_client.get("/api/v1/health/")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "status" in data
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "version" in data
        assert "environment" in data
    
    @pytest.mark.asyncio
    async def test_detailed_health_check(self, async_client: AsyncClient):
        """Test detailed health check endpoint"""
        response = await async_client.get("/api/v1/health/detailed")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "status" in data
        assert "components" in data
        assert "database" in data["components"]
        assert "market_data" in data["components"]
        assert "azure_openai" in data["components"]
    
    @pytest.mark.asyncio
    async def test_readiness_check(self, async_client: AsyncClient):
        """Test readiness probe endpoint"""
        response = await async_client.get("/api/v1/health/readiness")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "status" in data
        assert data["status"] in ["ready", "not_ready"]
    
    @pytest.mark.asyncio
    async def test_liveness_check(self, async_client: AsyncClient):
        """Test liveness probe endpoint"""
        response = await async_client.get("/api/v1/health/liveness")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "status" in data
        assert data["status"] == "alive"
        assert "timestamp" in data