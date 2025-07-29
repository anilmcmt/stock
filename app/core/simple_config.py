"""
Simple configuration without Pydantic for debugging
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class SimpleSettings:
    """Simple settings class without Pydantic validation"""
    
    def __init__(self):
        # Application
        self.APP_NAME = "Indian Stocks Expert API"
        self.VERSION = "2.0.0"
        self.ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
        self.DEBUG = os.getenv("DEBUG", "True").lower() == "true"
        
        # Server Configuration
        self.HOST = os.getenv("HOST", "0.0.0.0")
        self.PORT = int(os.getenv("PORT", "8000"))
        self.WORKERS = int(os.getenv("WORKERS", "4"))
        
        # Security
        self.SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
        self.ALLOWED_HOSTS = os.getenv("ALLOWED_HOSTS", "*").split(",")
        self.JWT_ALGORITHM = "HS256"
        self.JWT_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days
        
        # Database
        self.DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./indian_stocks.db")
        self.DATABASE_POOL_SIZE = int(os.getenv("DATABASE_POOL_SIZE", "10"))
        self.DATABASE_MAX_OVERFLOW = int(os.getenv("DATABASE_MAX_OVERFLOW", "20"))
        
        # Redis Cache
        self.REDIS_URL = os.getenv("REDIS_URL")
        self.CACHE_TTL = int(os.getenv("CACHE_TTL", "300"))
        
        # Rate Limiting
        self.RATE_LIMIT_PER_MINUTE = int(os.getenv("RATE_LIMIT_PER_MINUTE", "100"))
        self.PREMIUM_RATE_LIMIT = int(os.getenv("PREMIUM_RATE_LIMIT", "1000"))
        
        # Azure OpenAI
        self.AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY", "")
        self.AZURE_OPENAI_ENDPOINT = os.getenv("ENDPOINT_URL", "")
        self.AZURE_OPENAI_DEPLOYMENT = os.getenv("DEPLOYMENT_NAME", "gpt-4.1")
        self.AZURE_OPENAI_VERSION = os.getenv("API_VERSION", "2025-01-01-preview")
        
        # External APIs
        self.ALPHA_VANTAGE_API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY")
        self.POLYGON_API_KEY = os.getenv("POLYGON_API_KEY")
        
        # Groww Trading API
        self.GROWW_API_KEY = os.getenv("GROWW_API_KEY")
        self.GROWW_JWT_TOKEN = os.getenv("GROWW_JWT_TOKEN")
        self.GROWW_BASE_URL = "https://api.groww.in"
        
        # Market Data
        self.MARKET_DATA_REFRESH_INTERVAL = int(os.getenv("MARKET_DATA_REFRESH_INTERVAL", "60"))
        self.TRADING_HOURS_START = "09:15"
        self.TRADING_HOURS_END = "15:30"
        
        # Logging
        self.LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
        self.LOG_FILE = os.getenv("LOG_FILE", "logs/app.log")
        self.LOG_MAX_SIZE = os.getenv("LOG_MAX_SIZE", "10MB")
        self.LOG_BACKUP_COUNT = int(os.getenv("LOG_BACKUP_COUNT", "5"))
        
        # Monitoring
        self.ENABLE_METRICS = os.getenv("ENABLE_METRICS", "True").lower() == "true"
        self.SENTRY_DSN = os.getenv("SENTRY_DSN")
        
        # Business Logic
        self.DEFAULT_INVESTMENT_AMOUNT = 50000
        self.MAX_DAILY_TRADES = 50
        self.MAX_POSITION_SIZE = 100000
        self.RISK_PER_TRADE = 0.02
        
        # Data Storage
        self.DATA_DIRECTORY = "data"
        self.TEMP_DIRECTORY = "temp"
    
    @property
    def database_url_sync(self):
        """Synchronous database URL for SQLAlchemy"""
        return self.DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://")
    
    @property
    def database_url_async(self):
        """Asynchronous database URL for SQLAlchemy"""
        return self.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")
    
    @property
    def is_production(self):
        return self.ENVIRONMENT == "production"
    
    @property
    def is_development(self):
        return self.ENVIRONMENT == "development"
    
    def get_database_config(self):
        """Get database configuration dict"""
        return {
            "pool_size": self.DATABASE_POOL_SIZE,
            "max_overflow": self.DATABASE_MAX_OVERFLOW,
            "pool_pre_ping": True,
            "pool_recycle": 3600,
        }

# Create global settings instance
settings = SimpleSettings()

# Ensure directories exist
from pathlib import Path

def ensure_directories():
    """Create necessary directories if they don't exist"""
    directories = [
        settings.DATA_DIRECTORY,
        settings.TEMP_DIRECTORY,
        "logs",
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)

# Initialize directories
ensure_directories()