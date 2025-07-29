"""
Database configuration and connection management
"""

from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, Session
from contextlib import asynccontextmanager
import logging
from typing import AsyncGenerator

from ..core.simple_config import settings

logger = logging.getLogger(__name__)

# SQLAlchemy setup
Base = declarative_base()
metadata = MetaData()

# Sync engine for migrations and initial setup
# For SQLite, don't use pool settings
if settings.DATABASE_URL.startswith("sqlite"):
    sync_engine = create_engine(settings.DATABASE_URL)
else:
    # For PostgreSQL, use psycopg2
    sync_url = settings.DATABASE_URL
    if sync_url.startswith("postgresql://"):
        sync_url = sync_url.replace("postgresql://", "postgresql+psycopg2://")
    sync_engine = create_engine(
        sync_url,
        **settings.get_database_config()
    )

# Async engine for FastAPI
# For SQLite, use aiosqlite driver
if settings.DATABASE_URL.startswith("sqlite"):
    # Convert sqlite:/// to sqlite+aiosqlite:///
    if settings.DATABASE_URL.startswith("sqlite:///"):
        async_url = settings.DATABASE_URL.replace("sqlite:///", "sqlite+aiosqlite:///")
    else:
        # Handle relative paths like sqlite:./
        async_url = settings.DATABASE_URL.replace("sqlite:", "sqlite+aiosqlite:")
    
    async_engine = create_async_engine(
        async_url,
        echo=not settings.is_production,
        future=True
    )
else:
    # For PostgreSQL, use asyncpg
    async_url = settings.DATABASE_URL
    if async_url.startswith("postgresql://"):
        async_url = async_url.replace("postgresql://", "postgresql+asyncpg://")
    
    async_engine = create_async_engine(
        async_url,
        echo=not settings.is_production,
        future=True
    )

# Session makers
AsyncSessionLocal = sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False
)

SyncSessionLocal = sessionmaker(
    bind=sync_engine,
    autocommit=False,
    autoflush=False
)

async def init_db():
    """
    Initialize database and create tables
    """
    try:
        # Import all models to ensure they are registered
        from . import models  # noqa
        
        # Create tables
        async with async_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        logger.info("Database initialized successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise

async def close_db():
    """
    Close database connections
    """
    try:
        await async_engine.dispose()
        sync_engine.dispose()
        logger.info("Database connections closed")
    except Exception as e:
        logger.error(f"Error closing database connections: {e}")

@asynccontextmanager
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Async context manager for database sessions
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            logger.error(f"Database session error: {e}")
            raise
        finally:
            await session.close()

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency for FastAPI to get database session
    """
    async with get_db_session() as session:
        yield session

def get_sync_db() -> Session:
    """
    Get synchronous database session (for migrations, etc.)
    """
    return SyncSessionLocal()

class DatabaseManager:
    """
    Database manager class for advanced operations
    """
    
    def __init__(self):
        self.async_engine = async_engine
        self.sync_engine = sync_engine
    
    async def health_check(self) -> bool:
        """
        Check database connectivity
        """
        try:
            from sqlalchemy import text
            async with AsyncSessionLocal() as session:
                await session.execute(text("SELECT 1"))
            return True
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False
    
    async def get_connection_info(self) -> dict:
        """
        Get database connection information
        """
        try:
            from sqlalchemy import text
            async with AsyncSessionLocal() as session:
                # SQLite version query is different
                if settings.DATABASE_URL.startswith("sqlite"):
                    result = await session.execute(text("SELECT sqlite_version() as version"))
                else:
                    result = await session.execute(text("SELECT version() as version"))
                version = result.scalar()
                
                # Get connection pool info
                pool = self.async_engine.pool
                
                return {
                    "status": "connected",
                    "version": version,
                    "pool_size": pool.size(),
                    "checked_in": pool.checkedin(),
                    "checked_out": pool.checkedout(),
                    "overflow": pool.overflow(),
                    "invalid": pool.invalid()
                }
        except Exception as e:
            logger.error(f"Failed to get database info: {e}")
            return {
                "status": "error",
                "error": str(e)
            }
    
    async def execute_raw_query(self, query: str, params: dict = None):
        """
        Execute raw SQL query (use with caution)
        """
        async with AsyncSessionLocal() as session:
            result = await session.execute(query, params or {})
            await session.commit()
            return result
    
    async def backup_table(self, table_name: str, backup_name: str = None):
        """
        Create backup of a table
        """
        if not backup_name:
            from datetime import datetime
            backup_name = f"{table_name}_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        query = f"CREATE TABLE {backup_name} AS SELECT * FROM {table_name}"
        
        try:
            await self.execute_raw_query(query)
            logger.info(f"Created backup table: {backup_name}")
            return backup_name
        except Exception as e:
            logger.error(f"Failed to backup table {table_name}: {e}")
            raise

# Global database manager instance
db_manager = DatabaseManager()