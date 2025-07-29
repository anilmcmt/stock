"""
Test configuration and fixtures
"""

import pytest
import asyncio
from fastapi.testclient import TestClient
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.database import Base, get_db
from app.database.models import Stock, User
from main import app

# Test database URL
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

# Create test engine
test_engine = create_async_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(
    bind=test_engine,
    class_=AsyncSession,
    expire_on_commit=False
)

@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
async def async_db():
    """Create a test database session"""
    # Create tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Create session
    async with TestingSessionLocal() as session:
        yield session
    
    # Clean up
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

@pytest.fixture
async def override_get_db(async_db):
    """Override the get_db dependency"""
    async def _override_get_db():
        yield async_db
    
    app.dependency_overrides[get_db] = _override_get_db
    yield
    app.dependency_overrides.clear()

@pytest.fixture
def client():
    """Create a test client"""
    return TestClient(app)

@pytest.fixture
async def async_client(override_get_db):
    """Create an async test client"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

@pytest.fixture
async def sample_stock(async_db):
    """Create a sample stock for testing"""
    stock = Stock(
        symbol="RELIANCE",
        company_name="Reliance Industries Ltd",
        exchange="NSE",
        sector="Energy",
        current_price=2500.0,
        previous_close=2480.0,
        day_change=20.0,
        day_change_percent=0.81,
        volume=1000000,
        market_cap=1500000000000,
        pe_ratio=12.5,
        is_active=True
    )
    
    async_db.add(stock)
    await async_db.commit()
    await async_db.refresh(stock)
    
    return stock

@pytest.fixture
async def sample_user(async_db):
    """Create a sample user for testing"""
    user = User(
        email="test@example.com",
        username="testuser",
        hashed_password="hashedpassword123",
        full_name="Test User",
        is_active=True
    )
    
    async_db.add(user)
    await async_db.commit()
    await async_db.refresh(user)
    
    return user

@pytest.fixture
def mock_yfinance_data():
    """Mock yfinance data"""
    return {
        "regularMarketPrice": 2500.0,
        "previousClose": 2480.0,
        "regularMarketChange": 20.0,
        "regularMarketChangePercent": 0.81,
        "regularMarketVolume": 1000000,
        "marketCap": 1500000000000,
        "trailingPE": 12.5,
        "longName": "Reliance Industries Ltd",
        "sector": "Energy"
    }

@pytest.fixture
def mock_ai_response():
    """Mock AI service response"""
    return {
        "analysis": "This is a strong stock with good fundamentals",
        "recommendation": "BUY",
        "confidence_score": 85,
        "expected_return": 15.0,
        "risk_factors": ["Market volatility", "Oil price dependency"],
        "key_catalysts": ["Digital expansion", "Green energy transition"],
        "target_price_reasoning": "Based on DCF analysis and peer comparison"
    }