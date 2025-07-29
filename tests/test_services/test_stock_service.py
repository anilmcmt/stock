"""
Test stock service functionality
"""

import pytest
from unittest.mock import patch, MagicMock
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.stock_service import StockService
from app.models.stock_models import (
    StockAnalysisRequest, RecommendationRequest, 
    SearchStocksRequest, Exchange, RiskLevel, TimeHorizon
)

class TestStockService:
    """Test StockService functionality"""
    
    @pytest.fixture
    def stock_service(self, async_db: AsyncSession):
        """Create StockService instance"""
        return StockService(async_db)
    
    @pytest.mark.asyncio
    async def test_get_market_overview(self, stock_service: StockService):
        """Test market overview generation"""
        with patch('app.services.stock_service.StockService._get_top_stocks_by_change') as mock_top:
            with patch('app.services.stock_service.StockService._get_most_active_stocks') as mock_active:
                mock_top.return_value = []
                mock_active.return_value = []
                
                overview = await stock_service.get_market_overview()
                
                assert "market_status" in overview
                assert "indices" in overview
                assert "market_sentiment" in overview
                assert overview["market_status"] in ["OPEN", "CLOSED"]
    
    @pytest.mark.asyncio
    async def test_search_stocks(self, stock_service: StockService, sample_stock):
        """Test stock search functionality"""
        search_request = SearchStocksRequest(
            query="RELIANCE",
            exchange=Exchange.NSE,
            limit=10
        )
        
        results = await stock_service.search_stocks(search_request)
        
        assert results.query == "RELIANCE"
        assert isinstance(results.results, list)
        assert results.total_found >= 0
    
    @pytest.mark.asyncio
    async def test_get_stock_info_existing(self, stock_service: StockService, sample_stock):
        """Test getting existing stock info"""
        stock_info = await stock_service.get_stock_info(sample_stock.symbol, "NSE")
        
        assert stock_info is not None
        assert stock_info.symbol == sample_stock.symbol
        assert stock_info.company_name == sample_stock.company_name
        assert stock_info.current_price == sample_stock.current_price
    
    @pytest.mark.asyncio
    async def test_get_stock_info_not_found(self, stock_service: StockService):
        """Test getting non-existent stock info"""
        with patch('app.services.stock_service.StockService._fetch_and_create_stock') as mock_fetch:
            mock_fetch.return_value = None
            
            stock_info = await stock_service.get_stock_info("NOTFOUND", "NSE")
            
            assert stock_info is None
    
    @pytest.mark.asyncio
    async def test_analyze_stock(self, stock_service: StockService, sample_stock, mock_ai_response):
        """Test stock analysis"""
        # Mock AI service
        mock_ai_service = MagicMock()
        mock_ai_service.analyze_stock.return_value = mock_ai_response
        
        # Mock getting stock info
        with patch.object(stock_service, 'get_stock_info') as mock_get_stock:
            mock_get_stock.return_value = stock_service._stock_to_info(sample_stock)
            
            request = StockAnalysisRequest(
                symbol=sample_stock.symbol,
                exchange=Exchange.NSE,
                include_technical=True,
                include_fundamental=True,
                include_news=True
            )
            
            analysis = await stock_service.analyze_stock(request, mock_ai_service)
            
            assert analysis.stock_info.symbol == sample_stock.symbol
            assert analysis.recommendation is not None
            assert analysis.confidence_score > 0
            assert analysis.target_price > 0
    
    @pytest.mark.asyncio
    async def test_get_recommendations(self, stock_service: StockService, sample_stock, mock_ai_response):
        """Test getting stock recommendations"""
        # Mock AI service
        mock_ai_service = MagicMock()
        mock_ai_service.analyze_stock.return_value = mock_ai_response
        
        # Mock getting candidate stocks
        with patch.object(stock_service, '_get_recommendation_candidates') as mock_candidates:
            mock_candidates.return_value = [sample_stock]
            
            request = RecommendationRequest(
                investment_amount=50000,
                risk_level=RiskLevel.MODERATE,
                time_horizon=TimeHorizon.SIX_MONTHS,
                max_stocks=5
            )
            
            recommendations = await stock_service.get_recommendations(request, mock_ai_service)
            
            assert recommendations.total_amount == 50000
            assert recommendations.risk_level == RiskLevel.MODERATE
            assert len(recommendations.recommendations) > 0
            assert recommendations.expected_return > 0
    
    @pytest.mark.asyncio
    async def test_stock_to_info_conversion(self, stock_service: StockService, sample_stock):
        """Test converting Stock model to StockInfo"""
        stock_info = stock_service._stock_to_info(sample_stock)
        
        assert stock_info.symbol == sample_stock.symbol
        assert stock_info.company_name == sample_stock.company_name
        assert stock_info.current_price == sample_stock.current_price
        assert stock_info.exchange == Exchange(sample_stock.exchange)
    
    @pytest.mark.asyncio
    async def test_fetch_and_create_stock(self, stock_service: StockService, mock_yfinance_data):
        """Test fetching and creating new stock"""
        with patch('yfinance.Ticker') as mock_ticker:
            mock_ticker_instance = MagicMock()
            mock_ticker_instance.info = mock_yfinance_data
            mock_ticker.return_value = mock_ticker_instance
            
            stock = await stock_service._fetch_and_create_stock("TESTSTOCK", "NSE")
            
            assert stock is not None
            assert stock.symbol == "TESTSTOCK"
            assert stock.exchange == "NSE"
            assert stock.current_price == mock_yfinance_data["regularMarketPrice"]
    
    @pytest.mark.asyncio
    async def test_update_stock_market_data(self, stock_service: StockService, sample_stock, mock_yfinance_data):
        """Test updating stock market data"""
        with patch('yfinance.Ticker') as mock_ticker:
            mock_ticker_instance = MagicMock()
            mock_ticker_instance.info = mock_yfinance_data
            mock_ticker.return_value = mock_ticker_instance
            
            original_price = sample_stock.current_price
            await stock_service._update_stock_market_data(sample_stock)
            
            # Price should be updated to mock data value
            assert sample_stock.current_price == mock_yfinance_data["regularMarketPrice"]
            assert sample_stock.last_updated is not None
    
    @pytest.mark.asyncio
    async def test_get_sectors_overview(self, stock_service: StockService, sample_stock):
        """Test getting sectors overview"""
        sectors = await stock_service.get_sectors_overview()
        
        assert "sectors" in sectors
        assert isinstance(sectors["sectors"], list)
    
    @pytest.mark.asyncio
    async def test_get_top_stocks(self, stock_service: StockService, sample_stock):
        """Test getting top stocks by category"""
        with patch.object(stock_service, '_get_top_stocks_by_change') as mock_top:
            mock_top.return_value = [sample_stock]
            
            top_gainers = await stock_service.get_top_stocks("gainers", 5)
            
            assert isinstance(top_gainers, list)
            assert len(top_gainers) > 0
            assert top_gainers[0].symbol == sample_stock.symbol
    
    @pytest.mark.asyncio
    async def test_error_handling(self, stock_service: StockService):
        """Test error handling in service methods"""
        # Test with invalid symbol that would cause yfinance to fail
        with patch('yfinance.Ticker') as mock_ticker:
            mock_ticker.side_effect = Exception("Network error")
            
            stock = await stock_service._fetch_and_create_stock("INVALID", "NSE")
            
            assert stock is None  # Should handle error gracefully