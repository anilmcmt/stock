"""
Test stock API endpoints
"""

import pytest
from httpx import AsyncClient
from unittest.mock import patch, MagicMock

class TestStockEndpoints:
    """Test stock-related API endpoints"""
    
    @pytest.mark.asyncio
    async def test_get_market_overview(self, async_client: AsyncClient):
        """Test market overview endpoint"""
        with patch('app.services.stock_service.StockService.get_market_overview') as mock_overview:
            mock_overview.return_value = {
                "market_status": "OPEN",
                "indices": {
                    "NIFTY50": {"value": 22000.0, "change": 150.5, "change_percent": 0.69}
                },
                "top_gainers": [],
                "top_losers": [],
                "most_active": [],
                "market_sentiment": "BULLISH",
                "key_events": []
            }
            
            response = await async_client.get("/api/v1/stocks/overview")
            
            assert response.status_code == 200
            data = response.json()
            
            assert "market_status" in data
            assert "indices" in data
            assert "top_gainers" in data
            assert "market_sentiment" in data
    
    @pytest.mark.asyncio
    async def test_search_stocks(self, async_client: AsyncClient):
        """Test stock search endpoint"""
        with patch('app.services.stock_service.StockService.search_stocks') as mock_search:
            mock_search.return_value = {
                "query": "RELIANCE",
                "results": [
                    {
                        "id": "1",
                        "symbol": "RELIANCE",
                        "company_name": "Reliance Industries Ltd",
                        "exchange": "NSE",
                        "current_price": 2500.0,
                        "sector": "Energy"
                    }
                ],
                "total_found": 1
            }
            
            response = await async_client.get("/api/v1/stocks/search?query=RELIANCE")
            
            assert response.status_code == 200
            data = response.json()
            
            assert "query" in data
            assert "results" in data
            assert "total_found" in data
            assert len(data["results"]) > 0
    
    @pytest.mark.asyncio
    async def test_get_stock_info(self, async_client: AsyncClient, sample_stock):
        """Test get stock info endpoint"""
        response = await async_client.get(f"/api/v1/stocks/{sample_stock.symbol}")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["symbol"] == sample_stock.symbol
        assert data["company_name"] == sample_stock.company_name
        assert data["current_price"] == sample_stock.current_price
    
    @pytest.mark.asyncio
    async def test_get_stock_info_not_found(self, async_client: AsyncClient):
        """Test get stock info for non-existent stock"""
        response = await async_client.get("/api/v1/stocks/NOTFOUND")
        
        assert response.status_code == 404
        data = response.json()
        
        assert "error" in data
        assert "not found" in data["error"]["message"].lower()
    
    @pytest.mark.asyncio
    async def test_analyze_stock(self, async_client: AsyncClient, sample_stock, mock_ai_response):
        """Test stock analysis endpoint"""
        with patch('app.services.stock_service.StockService.analyze_stock') as mock_analyze:
            mock_analyze.return_value = {
                "stock_info": {
                    "symbol": sample_stock.symbol,
                    "company_name": sample_stock.company_name,
                    "current_price": sample_stock.current_price
                },
                "ai_analysis": mock_ai_response["analysis"],
                "recommendation": mock_ai_response["recommendation"],
                "confidence_score": mock_ai_response["confidence_score"],
                "target_price": 2875.0,
                "upside_potential": mock_ai_response["expected_return"],
                "risk_factors": mock_ai_response["risk_factors"],
                "key_catalysts": mock_ai_response["key_catalysts"]
            }
            
            analysis_request = {
                "symbol": sample_stock.symbol,
                "exchange": "NSE",
                "include_technical": True,
                "include_fundamental": True,
                "include_news": True
            }
            
            response = await async_client.post(
                f"/api/v1/stocks/{sample_stock.symbol}/analyze",
                json=analysis_request
            )
            
            assert response.status_code == 200
            data = response.json()
            
            assert "stock_info" in data
            assert "ai_analysis" in data
            assert "recommendation" in data
            assert "confidence_score" in data
    
    @pytest.mark.asyncio
    async def test_get_recommendations(self, async_client: AsyncClient, mock_ai_response):
        """Test stock recommendations endpoint"""
        with patch('app.services.stock_service.StockService.get_recommendations') as mock_recommendations:
            mock_recommendations.return_value = {
                "total_amount": 50000.0,
                "risk_level": "moderate",
                "recommendations": [
                    {
                        "stock_info": {
                            "symbol": "RELIANCE",
                            "company_name": "Reliance Industries Ltd",
                            "current_price": 2500.0
                        },
                        "recommendation": "BUY",
                        "entry_price": 2500.0,
                        "target_price": 2875.0,
                        "position_size": 10000.0,
                        "ai_score": 85,
                        "analysis": "Strong fundamentals",
                        "upside_percent": 15.0
                    }
                ],
                "portfolio_allocation": {"Energy": 20.0, "IT": 30.0},
                "risk_summary": "Moderate risk portfolio",
                "expected_return": 12.5
            }
            
            recommendation_request = {
                "investment_amount": 50000,
                "risk_level": "moderate",
                "time_horizon": "6 Months",
                "max_stocks": 5
            }
            
            response = await async_client.post(
                "/api/v1/stocks/recommendations",
                json=recommendation_request
            )
            
            assert response.status_code == 200
            data = response.json()
            
            assert "total_amount" in data
            assert "recommendations" in data
            assert "portfolio_allocation" in data
            assert "expected_return" in data
    
    @pytest.mark.asyncio
    async def test_compare_stocks(self, async_client: AsyncClient):
        """Test stock comparison endpoint"""
        with patch('app.services.stock_service.StockService.compare_stocks') as mock_compare:
            mock_compare.return_value = {
                "symbols": ["RELIANCE", "TCS"],
                "comparison_data": {
                    "RELIANCE": {"current_price": 2500.0, "pe_ratio": 12.5},
                    "TCS": {"current_price": 3500.0, "pe_ratio": 25.0}
                },
                "ai_analysis": "RELIANCE offers better value",
                "recommendation": "RELIANCE is recommended for value investors"
            }
            
            comparison_request = {
                "symbols": ["RELIANCE", "TCS"]
            }
            
            response = await async_client.post(
                "/api/v1/stocks/compare",
                json=comparison_request
            )
            
            assert response.status_code == 200
            data = response.json()
            
            assert "symbols" in data
            assert "comparison_data" in data
            assert "ai_analysis" in data
            assert "recommendation" in data
    
    @pytest.mark.asyncio
    async def test_get_price_history(self, async_client: AsyncClient, sample_stock):
        """Test price history endpoint"""
        with patch('app.services.stock_service.StockService.get_price_history') as mock_history:
            mock_history.return_value = {
                "symbol": sample_stock.symbol,
                "period": "1y",
                "interval": "1d",
                "data": [
                    {
                        "date": "2024-01-01T00:00:00",
                        "open_price": 2400.0,
                        "high_price": 2520.0,
                        "low_price": 2380.0,
                        "close_price": 2500.0,
                        "volume": 1000000
                    }
                ],
                "summary": {
                    "total_records": 252,
                    "start_price": 2200.0,
                    "end_price": 2500.0,
                    "total_return_percent": 13.64
                }
            }
            
            response = await async_client.get(
                f"/api/v1/stocks/{sample_stock.symbol}/history?period=1y&interval=1d"
            )
            
            assert response.status_code == 200
            data = response.json()
            
            assert "symbol" in data
            assert "data" in data
            assert "summary" in data
            assert len(data["data"]) > 0
    
    @pytest.mark.asyncio
    async def test_validation_errors(self, async_client: AsyncClient):
        """Test validation error handling"""
        # Test invalid recommendation request
        invalid_request = {
            "investment_amount": -1000,  # Invalid negative amount
            "risk_level": "invalid_risk",  # Invalid risk level
            "time_horizon": "1 Week",
            "max_stocks": 100  # Too many stocks
        }
        
        response = await async_client.post(
            "/api/v1/stocks/recommendations",
            json=invalid_request
        )
        
        assert response.status_code == 422  # Validation error
        
    @pytest.mark.asyncio
    async def test_rate_limiting(self, async_client: AsyncClient):
        """Test rate limiting functionality"""
        # This test would need to be adjusted based on your rate limiting configuration
        # For now, just test that the endpoint is accessible
        response = await async_client.get("/api/v1/stocks/overview")
        assert response.status_code == 200
        
        # Check rate limit headers are present
        assert "X-RateLimit-Limit" in response.headers
        assert "X-RateLimit-Remaining" in response.headers