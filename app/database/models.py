"""
SQLAlchemy models for the Indian Stocks Expert API
"""

from sqlalchemy import (
    Column, Integer, String, Float, DateTime, Boolean, Text, 
    JSON, ForeignKey, Index, UniqueConstraint, CheckConstraint
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
from typing import Optional
import uuid

from .database import Base

class TimestampMixin:
    """Mixin for adding timestamp fields"""
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)

class User(Base, TimestampMixin):
    """User model for authentication and personalization"""
    
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    is_active = Column(Boolean, default=True, nullable=False)
    is_premium = Column(Boolean, default=False, nullable=False)
    last_login = Column(DateTime)
    
    # User preferences
    preferences = Column(JSON, default=dict)
    api_key = Column(String(255), unique=True, index=True)
    rate_limit_tier = Column(String(50), default="standard")
    
    # Relationships
    portfolios = relationship("Portfolio", back_populates="user", cascade="all, delete-orphan")
    recommendations = relationship("Recommendation", back_populates="user", cascade="all, delete-orphan")
    chat_sessions = relationship("ChatSession", back_populates="user", cascade="all, delete-orphan")
    trading_accounts = relationship("TradingAccount", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User {self.username}>"

class Stock(Base, TimestampMixin):
    """Stock information model"""
    
    __tablename__ = "stocks"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    symbol = Column(String(20), unique=True, nullable=False, index=True)
    company_name = Column(String(255), nullable=False)
    sector = Column(String(100))
    industry = Column(String(100))
    exchange = Column(String(10), nullable=False)  # NSE, BSE
    
    # Current market data
    current_price = Column(Float)
    previous_close = Column(Float)
    day_change = Column(Float)
    day_change_percent = Column(Float)
    volume = Column(Integer)
    market_cap = Column(Float)
    
    # Fundamental data
    pe_ratio = Column(Float)
    pb_ratio = Column(Float)
    dividend_yield = Column(Float)
    eps = Column(Float)
    book_value = Column(Float)
    
    # Technical indicators (cached)
    rsi = Column(Float)
    macd = Column(Float)
    macd_signal = Column(Float)
    bb_upper = Column(Float)
    bb_middle = Column(Float)
    bb_lower = Column(Float)
    
    # Metadata
    last_updated = Column(DateTime, default=func.now())
    is_active = Column(Boolean, default=True)
    
    # Relationships
    recommendations = relationship("Recommendation", back_populates="stock")
    portfolio_holdings = relationship("PortfolioHolding", back_populates="stock")
    price_history = relationship("PriceHistory", back_populates="stock", cascade="all, delete-orphan")
    trading_signals = relationship("TradingSignal", back_populates="stock")
    
    # Indexes
    __table_args__ = (
        Index('idx_stock_symbol_exchange', 'symbol', 'exchange'),
        Index('idx_stock_sector', 'sector'),
        Index('idx_stock_updated', 'last_updated'),
    )
    
    def __repr__(self):
        return f"<Stock {self.symbol}>"

class PriceHistory(Base):
    """Historical price data"""
    
    __tablename__ = "price_history"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    stock_id = Column(String, ForeignKey("stocks.id"), nullable=False)
    date = Column(DateTime, nullable=False)
    
    # OHLCV data
    open_price = Column(Float, nullable=False)
    high_price = Column(Float, nullable=False)
    low_price = Column(Float, nullable=False)
    close_price = Column(Float, nullable=False)
    volume = Column(Integer, nullable=False)
    
    # Adjusted prices
    adj_close = Column(Float)
    
    # Relationships
    stock = relationship("Stock", back_populates="price_history")
    
    # Constraints and indexes
    __table_args__ = (
        UniqueConstraint('stock_id', 'date', name='unique_stock_date'),
        Index('idx_price_stock_date', 'stock_id', 'date'),
        Index('idx_price_date', 'date'),
    )
    
    def __repr__(self):
        return f"<PriceHistory {self.stock_id} {self.date}>"

class Portfolio(Base, TimestampMixin):
    """User portfolio model"""
    
    __tablename__ = "portfolios"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    
    # Portfolio metrics
    total_value = Column(Float, default=0.0)
    total_invested = Column(Float, default=0.0)
    total_pnl = Column(Float, default=0.0)
    total_pnl_percent = Column(Float, default=0.0)
    
    # Portfolio settings
    risk_tolerance = Column(String(20), default="moderate")  # conservative, moderate, aggressive
    investment_goal = Column(String(100))
    time_horizon = Column(String(50))
    
    # Metadata
    is_active = Column(Boolean, default=True)
    is_default = Column(Boolean, default=False)
    
    # Relationships
    user = relationship("User", back_populates="portfolios")
    holdings = relationship("PortfolioHolding", back_populates="portfolio", cascade="all, delete-orphan")
    transactions = relationship("Transaction", back_populates="portfolio", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Portfolio {self.name}>"

class PortfolioHolding(Base, TimestampMixin):
    """Individual stock holdings in a portfolio"""
    
    __tablename__ = "portfolio_holdings"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    portfolio_id = Column(String, ForeignKey("portfolios.id"), nullable=False)
    stock_id = Column(String, ForeignKey("stocks.id"), nullable=False)
    
    # Position data
    quantity = Column(Integer, nullable=False)
    average_price = Column(Float, nullable=False)
    current_price = Column(Float)
    
    # Calculated fields
    invested_amount = Column(Float, nullable=False)
    current_value = Column(Float)
    pnl = Column(Float)
    pnl_percent = Column(Float)
    
    # Position status
    is_active = Column(Boolean, default=True)
    
    # Relationships
    portfolio = relationship("Portfolio", back_populates="holdings")
    stock = relationship("Stock", back_populates="portfolio_holdings")
    
    # Constraints
    __table_args__ = (
        UniqueConstraint('portfolio_id', 'stock_id', name='unique_portfolio_stock'),
        CheckConstraint('quantity > 0', name='positive_quantity'),
        CheckConstraint('average_price > 0', name='positive_average_price'),
    )
    
    def __repr__(self):
        return f"<Holding {self.stock_id} x{self.quantity}>"

class Transaction(Base, TimestampMixin):
    """Transaction history model"""
    
    __tablename__ = "transactions"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    portfolio_id = Column(String, ForeignKey("portfolios.id"), nullable=False)
    stock_id = Column(String, ForeignKey("stocks.id"), nullable=False)
    
    # Transaction details
    transaction_type = Column(String(10), nullable=False)  # BUY, SELL
    quantity = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)
    amount = Column(Float, nullable=False)
    
    # Fees and charges
    brokerage = Column(Float, default=0.0)
    taxes = Column(Float, default=0.0)
    total_charges = Column(Float, default=0.0)
    net_amount = Column(Float, nullable=False)
    
    # Transaction metadata
    transaction_date = Column(DateTime, default=func.now())
    notes = Column(Text)
    order_id = Column(String(100))  # External order ID
    
    # Relationships
    portfolio = relationship("Portfolio", back_populates="transactions")
    stock = relationship("Stock")
    
    # Constraints
    __table_args__ = (
        CheckConstraint("transaction_type IN ('BUY', 'SELL')", name='valid_transaction_type'),
        CheckConstraint('quantity > 0', name='positive_quantity'),
        CheckConstraint('price > 0', name='positive_price'),
        Index('idx_transaction_date', 'transaction_date'),
        Index('idx_transaction_portfolio', 'portfolio_id'),
    )
    
    def __repr__(self):
        return f"<Transaction {self.transaction_type} {self.stock_id}>"

class Recommendation(Base, TimestampMixin):
    """AI recommendation model"""
    
    __tablename__ = "recommendations"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    stock_id = Column(String, ForeignKey("stocks.id"), nullable=False)
    
    # Recommendation details
    recommendation_type = Column(String(20), nullable=False)  # STRONG_BUY, BUY, HOLD, SELL, STRONG_SELL
    entry_price = Column(Float, nullable=False)
    target_price = Column(Float, nullable=False)
    stop_loss = Column(Float)
    
    # AI analysis
    ai_score = Column(Float, nullable=False)  # 0-100
    confidence_level = Column(String(20), nullable=False)  # HIGH, MEDIUM, LOW
    analysis_text = Column(Text, nullable=False)
    
    # Recommendation status
    status = Column(String(20), default="ACTIVE")  # ACTIVE, CLOSED, EXPIRED
    
    # Performance tracking
    exit_price = Column(Float)
    actual_return = Column(Float)
    return_percent = Column(Float)
    
    # Metadata
    recommendation_date = Column(DateTime, default=func.now())
    expiry_date = Column(DateTime)
    closed_date = Column(DateTime)
    
    # Relationships
    user = relationship("User", back_populates="recommendations")
    stock = relationship("Stock", back_populates="recommendations")
    
    # Constraints
    __table_args__ = (
        CheckConstraint("recommendation_type IN ('STRONG_BUY', 'BUY', 'HOLD', 'SELL', 'STRONG_SELL')", 
                       name='valid_recommendation_type'),
        CheckConstraint("status IN ('ACTIVE', 'CLOSED', 'EXPIRED')", name='valid_status'),
        CheckConstraint("confidence_level IN ('HIGH', 'MEDIUM', 'LOW')", name='valid_confidence'),
        CheckConstraint('ai_score >= 0 AND ai_score <= 100', name='valid_ai_score'),
        Index('idx_recommendation_user_date', 'user_id', 'recommendation_date'),
        Index('idx_recommendation_stock', 'stock_id'),
        Index('idx_recommendation_status', 'status'),
    )
    
    def __repr__(self):
        return f"<Recommendation {self.recommendation_type} {self.stock_id}>"

class TradingSignal(Base, TimestampMixin):
    """Trading signals and alerts"""
    
    __tablename__ = "trading_signals"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    stock_id = Column(String, ForeignKey("stocks.id"), nullable=False)
    
    # Signal details
    signal_type = Column(String(20), nullable=False)  # BUY, SELL, WATCH, ANALYSIS
    signal_strength = Column(String(20), nullable=False)  # STRONG, MEDIUM, WEAK
    price = Column(Float, nullable=False)
    message = Column(Text, nullable=False)
    
    # Technical levels
    support_level = Column(Float)
    resistance_level = Column(Float)
    target_level = Column(Float)
    stop_loss_level = Column(Float)
    
    # Metadata
    signal_date = Column(DateTime, default=func.now())
    is_active = Column(Boolean, default=True)
    confidence_score = Column(Float)  # 0-100
    
    # Relationships
    stock = relationship("Stock", back_populates="trading_signals")
    
    # Constraints
    __table_args__ = (
        CheckConstraint("signal_type IN ('BUY', 'SELL', 'WATCH', 'ANALYSIS')", name='valid_signal_type'),
        CheckConstraint("signal_strength IN ('STRONG', 'MEDIUM', 'WEAK')", name='valid_signal_strength'),
        Index('idx_signal_stock_date', 'stock_id', 'signal_date'),
        Index('idx_signal_type', 'signal_type'),
        Index('idx_signal_active', 'is_active'),
    )
    
    def __repr__(self):
        return f"<TradingSignal {self.signal_type} {self.stock_id}>"

class ChatSession(Base, TimestampMixin):
    """AI chat session model"""
    
    __tablename__ = "chat_sessions"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    
    # Session details
    session_name = Column(String(255))
    is_active = Column(Boolean, default=True)
    
    # Session metadata
    total_messages = Column(Integer, default=0)
    last_message_at = Column(DateTime, default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="chat_sessions")
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<ChatSession {self.id}>"

class ChatMessage(Base, TimestampMixin):
    """Individual chat messages"""
    
    __tablename__ = "chat_messages"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String, ForeignKey("chat_sessions.id"), nullable=False)
    
    # Message details
    role = Column(String(20), nullable=False)  # USER, ASSISTANT
    content = Column(Text, nullable=False)
    
    # Message metadata
    message_order = Column(Integer, nullable=False)
    tokens_used = Column(Integer)
    
    # Relationships
    session = relationship("ChatSession", back_populates="messages")
    
    # Constraints
    __table_args__ = (
        CheckConstraint("role IN ('USER', 'ASSISTANT')", name='valid_role'),
        UniqueConstraint('session_id', 'message_order', name='unique_session_order'),
        Index('idx_message_session_order', 'session_id', 'message_order'),
    )
    
    def __repr__(self):
        return f"<ChatMessage {self.role} #{self.message_order}>"

class TradingAccount(Base, TimestampMixin):
    """Trading account configuration"""
    
    __tablename__ = "trading_accounts"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    
    # Account details
    broker_name = Column(String(100), nullable=False)
    account_number = Column(String(100))
    api_key = Column(String(255))
    api_secret = Column(String(255))
    
    # Trading settings
    auto_trading_enabled = Column(Boolean, default=False)
    max_position_size = Column(Float, default=100000)
    risk_per_trade = Column(Float, default=0.02)
    max_daily_trades = Column(Integer, default=50)
    
    # Account status
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    last_sync = Column(DateTime)
    
    # Relationships
    user = relationship("User", back_populates="trading_accounts")
    trades = relationship("Trade", back_populates="account", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<TradingAccount {self.broker_name}>"

class Trade(Base, TimestampMixin):
    """Executed trades model"""
    
    __tablename__ = "trades"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    account_id = Column(String, ForeignKey("trading_accounts.id"), nullable=False)
    stock_id = Column(String, ForeignKey("stocks.id"), nullable=False)
    
    # Trade details
    trade_type = Column(String(10), nullable=False)  # BUY, SELL
    quantity = Column(Integer, nullable=False)
    entry_price = Column(Float, nullable=False)
    exit_price = Column(Float)
    
    # Trade status
    status = Column(String(20), default="OPEN")  # OPEN, CLOSED, CANCELLED
    
    # Performance
    pnl = Column(Float)
    pnl_percent = Column(Float)
    
    # Metadata
    trade_date = Column(DateTime, default=func.now())
    close_date = Column(DateTime)
    external_order_id = Column(String(100))
    notes = Column(Text)
    
    # Relationships
    account = relationship("TradingAccount", back_populates="trades")
    stock = relationship("Stock")
    
    # Constraints
    __table_args__ = (
        CheckConstraint("trade_type IN ('BUY', 'SELL')", name='valid_trade_type'),
        CheckConstraint("status IN ('OPEN', 'CLOSED', 'CANCELLED')", name='valid_trade_status'),
        CheckConstraint('quantity > 0', name='positive_quantity'),
        CheckConstraint('entry_price > 0', name='positive_entry_price'),
        Index('idx_trade_account_date', 'account_id', 'trade_date'),
        Index('idx_trade_stock', 'stock_id'),
        Index('idx_trade_status', 'status'),
    )
    
    def __repr__(self):
        return f"<Trade {self.trade_type} {self.stock_id}>"

class MarketNews(Base, TimestampMixin):
    """Market news and analysis"""
    
    __tablename__ = "market_news"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # News details
    title = Column(String(500), nullable=False)
    content = Column(Text, nullable=False)
    summary = Column(Text)
    source = Column(String(100), nullable=False)
    category = Column(String(100))
    
    # Impact analysis
    sentiment = Column(String(20))  # POSITIVE, NEGATIVE, NEUTRAL
    market_impact = Column(String(20))  # HIGH, MEDIUM, LOW
    affected_stocks = Column(JSON)  # List of stock symbols
    
    # Metadata
    published_at = Column(DateTime, nullable=False)
    url = Column(String(500))
    image_url = Column(String(500))
    
    # Indexes
    __table_args__ = (
        Index('idx_news_published', 'published_at'),
        Index('idx_news_category', 'category'),
        Index('idx_news_sentiment', 'sentiment'),
    )
    
    def __repr__(self):
        return f"<MarketNews {self.title[:50]}>"

class SystemMetrics(Base, TimestampMixin):
    """System performance and usage metrics"""
    
    __tablename__ = "system_metrics"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # Metric details
    metric_name = Column(String(100), nullable=False)
    metric_value = Column(Float, nullable=False)
    metric_unit = Column(String(50))
    
    # Metadata
    recorded_at = Column(DateTime, default=func.now())
    tags = Column(JSON)  # Additional metadata
    
    # Indexes
    __table_args__ = (
        Index('idx_metrics_name_time', 'metric_name', 'recorded_at'),
    )
    
    def __repr__(self):
        return f"<SystemMetrics {self.metric_name}: {self.metric_value}>"