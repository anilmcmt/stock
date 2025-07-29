"""
FastAPI Configuration Management
Production-grade settings with environment validation
"""

from pydantic import validator, Field
from pydantic_settings import BaseSettings
from typing import List, Optional, Union
import os
from pathlib import Path

class Settings(BaseSettings):
    """
    Application settings with validation
    """
    
    # Application
    APP_NAME: str = "Indian Stocks Expert API"
    VERSION: str = "2.0.0"
    ENVIRONMENT: str = Field(default="development", env="ENVIRONMENT")
    DEBUG: bool = Field(default=True, env="DEBUG")
    
    # Server Configuration
    HOST: str = Field(default="0.0.0.0", env="HOST")
    PORT: int = Field(default=8000, env="PORT")
    WORKERS: int = Field(default=4, env="WORKERS")
    
    # Security
    SECRET_KEY: str = Field(default="your-secret-key-change-in-production", env="SECRET_KEY")
    ALLOWED_HOSTS: List[str] = Field(default=["*"], env="ALLOWED_HOSTS")
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # Database
    DATABASE_URL: str = Field(default="sqlite:///./indian_stocks.db", env="DATABASE_URL")
    DATABASE_POOL_SIZE: int = Field(default=10, env="DATABASE_POOL_SIZE")
    DATABASE_MAX_OVERFLOW: int = Field(default=20, env="DATABASE_MAX_OVERFLOW")
    
    # Redis Cache
    REDIS_URL: Optional[str] = Field(default=None, env="REDIS_URL")
    CACHE_TTL: int = Field(default=300, env="CACHE_TTL")  # 5 minutes
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = Field(default=100, env="RATE_LIMIT_PER_MINUTE")
    PREMIUM_RATE_LIMIT: int = Field(default=1000, env="PREMIUM_RATE_LIMIT")
    
    # Azure OpenAI
    AZURE_OPENAI_API_KEY: str = Field(default="", env="AZURE_OPENAI_API_KEY")
    AZURE_OPENAI_ENDPOINT: str = Field(default="", env="ENDPOINT_URL")
    AZURE_OPENAI_DEPLOYMENT: str = Field(default="gpt-4.1", env="DEPLOYMENT_NAME")
    AZURE_OPENAI_VERSION: str = Field(default="2025-01-01-preview", env="API_VERSION")
    
    # External APIs
    ALPHA_VANTAGE_API_KEY: Optional[str] = Field(default=None, env="ALPHA_VANTAGE_API_KEY")
    POLYGON_API_KEY: Optional[str] = Field(default=None, env="POLYGON_API_KEY")
    
    # Groww Trading API
    GROWW_API_KEY: Optional[str] = Field(default=None, env="GROWW_API_KEY")
    GROWW_JWT_TOKEN: Optional[str] = Field(default=None, env="GROWW_JWT_TOKEN")
    GROWW_BASE_URL: str = "https://api.groww.in"
    
    # Market Data
    MARKET_DATA_REFRESH_INTERVAL: int = Field(default=60, env="MARKET_DATA_REFRESH_INTERVAL")  # seconds
    TRADING_HOURS_START: str = "09:15"
    TRADING_HOURS_END: str = "15:30"
    
    # Logging
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    LOG_FILE: str = Field(default="logs/app.log", env="LOG_FILE")
    LOG_MAX_SIZE: str = Field(default="10MB", env="LOG_MAX_SIZE")
    LOG_BACKUP_COUNT: int = Field(default=5, env="LOG_BACKUP_COUNT")
    
    # Monitoring
    ENABLE_METRICS: bool = Field(default=True, env="ENABLE_METRICS")
    SENTRY_DSN: Optional[str] = Field(default=None, env="SENTRY_DSN")
    
    # Business Logic
    DEFAULT_INVESTMENT_AMOUNT: int = 50000
    MAX_DAILY_TRADES: int = 50
    MAX_POSITION_SIZE: int = 100000
    RISK_PER_TRADE: float = 0.02  # 2%
    
    # Data Storage
    DATA_DIRECTORY: str = "data"
    TEMP_DIRECTORY: str = "temp"
    
    @validator("ENVIRONMENT")
    def validate_environment(cls, v):
        if v not in ["development", "staging", "production"]:
            raise ValueError("Environment must be development, staging, or production")
        return v
    
    @validator("SECRET_KEY")
    def validate_secret_key(cls, v, values):
        if values.get("ENVIRONMENT") == "production" and v == "your-secret-key-change-in-production":
            raise ValueError("Secret key must be changed in production")
        if len(v) < 32:
            raise ValueError("Secret key must be at least 32 characters long")
        return v
    
    @validator("ALLOWED_HOSTS", pre=True)
    def parse_allowed_hosts(cls, v):
        if isinstance(v, str):
            return [host.strip() for host in v.split(",")]
        return v
    
    @validator("DATABASE_URL")
    def validate_database_url(cls, v):
        if not v:
            raise ValueError("Database URL is required")
        return v
    
    @validator("AZURE_OPENAI_API_KEY")
    def validate_azure_openai_key(cls, v):
        if not v or len(v) < 10:
            print("WARNING: Azure OpenAI API key is not configured properly. AI features will be limited.")
            return v  # Return empty string instead of raising error
        return v
    
    @validator("AZURE_OPENAI_ENDPOINT")
    def validate_azure_endpoint(cls, v):
        if not v or not v.startswith("https://"):
            print("WARNING: Azure OpenAI endpoint URL is not configured properly. AI features will be limited.")
            return v  # Return empty string instead of raising error
        return v
    
    @property
    def database_url_sync(self) -> str:
        """Synchronous database URL for SQLAlchemy"""
        return self.DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://")
    
    @property
    def database_url_async(self) -> str:
        """Asynchronous database URL for SQLAlchemy"""
        return self.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")
    
    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"
    
    @property
    def is_development(self) -> bool:
        return self.ENVIRONMENT == "development"
    
    def get_database_config(self) -> dict:
        """Get database configuration dict"""
        return {
            "pool_size": self.DATABASE_POOL_SIZE,
            "max_overflow": self.DATABASE_MAX_OVERFLOW,
            "pool_pre_ping": True,
            "pool_recycle": 3600,
        }
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Global settings instance
settings = Settings()

# Ensure directories exist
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