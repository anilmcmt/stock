import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time
import threading
import openai
import os
from typing import Dict, List, Any, Optional
import sqlite3
import json
from .multi_data_source import MultiDataSource

class LiveTradingAssistant:
    def __init__(self):
        openai.api_type = "azure"
        openai.api_base = os.getenv("ENDPOINT_URL", "https://vfin.openai.azure.com/")
        openai.api_version = "2025-01-01-preview"
        openai.api_key = os.getenv("AZURE_OPENAI_API_KEY")
        self.deployment = os.getenv("DEPLOYMENT_NAME", "gpt-4.1")
        
        # Initialize database for live alerts
        self.db_path = "data/live_alerts.db"
        self.init_alerts_database()
        
        # Initialize multi data source
        self.data_source = MultiDataSource()
        
        # Monitoring stocks
        self.monitored_stocks = {}
        self.is_monitoring = False
        self.monitoring_thread = None
        
        # Alert thresholds
        self.alert_thresholds = {
            'price_change_percent': 2.0,  # Alert on 2%+ move
            'volume_spike': 1.5,  # Alert on 50%+ volume spike
            'breakout_resistance': True,  # Alert on resistance breakout
            'breakdown_support': True,   # Alert on support breakdown
        }
    
    def init_alerts_database(self):
        """Initialize database for storing live alerts"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS live_alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_symbol TEXT NOT NULL,
                alert_type TEXT NOT NULL,  -- BUY, SELL, BREAKOUT, BREAKDOWN, NEWS
                price REAL NOT NULL,
                message TEXT NOT NULL,
                confidence_level TEXT,
                timeframe TEXT DEFAULT 'INTRADAY',
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active INTEGER DEFAULT 1
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS intraday_levels (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_symbol TEXT NOT NULL,
                support_1 REAL,
                support_2 REAL,
                resistance_1 REAL,
                resistance_2 REAL,
                pivot_point REAL,
                buy_zone_low REAL,
                buy_zone_high REAL,
                sell_zone_low REAL,
                sell_zone_high REAL,
                stop_loss REAL,
                target_1 REAL,
                target_2 REAL,
                market_sentiment TEXT,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def calculate_intraday_levels(self, symbol: str) -> Dict[str, Any]:
        """Calculate intraday support/resistance and buy/sell levels using multiple data sources"""
        try:
            # Get robust real-time data first
            live_data = self.data_source.get_robust_stock_data(symbol)
            
            if 'error' in live_data:
                return {'error': f'No live data for {symbol}: {live_data["error"]}'}
            
            current_price = live_data.get('current_price', 0)
            
            # Get historical data for technical analysis (fallback to Yahoo for historical)
            ticker = yf.Ticker(f"{symbol}.NS")
            
            # Get 5-day 1-minute data for intraday analysis
            intraday_data = ticker.history(period="5d", interval="5m")
            daily_data = ticker.history(period="30d", interval="1d")
            
            if intraday_data.empty or daily_data.empty:
                # Use live data for basic analysis
                return {
                    'symbol': symbol,
                    'current_price': current_price,
                    'change_percent': live_data.get('change_percent', 0),
                    'volume_ratio': 1.0,
                    'data_source': live_data.get('data_source_used', 'UNKNOWN'),
                    'market_sentiment': 'NEUTRAL',
                    'support_1': current_price * 0.98,
                    'resistance_1': current_price * 1.02,
                    'error': 'Limited historical data, using live data only'
                }
            
            # Use live current price instead of historical
            # current_price is already from live data above
            
            # Calculate pivot points (standard formula)
            yesterday_data = daily_data.iloc[-2]  # Previous day
            high = yesterday_data['High']
            low = yesterday_data['Low']
            close = yesterday_data['Close']
            
            pivot = (high + low + close) / 3
            resistance_1 = 2 * pivot - low
            support_1 = 2 * pivot - high
            resistance_2 = pivot + (high - low)
            support_2 = pivot - (high - low)
            
            # Calculate dynamic support/resistance from recent price action
            recent_highs = intraday_data['High'].rolling(20).max().tail(50)
            recent_lows = intraday_data['Low'].rolling(20).min().tail(50)
            
            # Key levels from price action
            key_resistance = recent_highs.quantile(0.75)
            key_support = recent_lows.quantile(0.25)
            
            # Volume analysis
            avg_volume = intraday_data['Volume'].tail(50).mean()
            current_volume = intraday_data['Volume'].tail(10).mean()
            volume_ratio = current_volume / avg_volume
            
            # Market sentiment based on price action
            price_change_5min = ((current_price - intraday_data['Close'].iloc[-6]) / intraday_data['Close'].iloc[-6]) * 100
            price_change_1h = ((current_price - intraday_data['Close'].iloc[-12]) / intraday_data['Close'].iloc[-12]) * 100
            
            if price_change_1h > 1 and volume_ratio > 1.2:
                sentiment = "BULLISH"
            elif price_change_1h < -1 and volume_ratio > 1.2:
                sentiment = "BEARISH"
            else:
                sentiment = "NEUTRAL"
            
            # Calculate buy/sell zones
            buy_zone_low = min(support_1, key_support) * 0.999  # Slightly below support
            buy_zone_high = min(support_1, key_support) * 1.002  # Slightly above support
            
            sell_zone_low = max(resistance_1, key_resistance) * 0.998  # Slightly below resistance
            sell_zone_high = max(resistance_1, key_resistance) * 1.001  # At resistance
            
            # Stop loss and targets
            if sentiment == "BULLISH":
                stop_loss = current_price * 0.985  # 1.5% stop loss
                target_1 = current_price * 1.02   # 2% target
                target_2 = current_price * 1.035  # 3.5% target
            else:
                stop_loss = current_price * 1.015  # 1.5% stop loss for short
                target_1 = current_price * 0.98   # 2% target for short
                target_2 = current_price * 0.965  # 3.5% target for short
            
            levels = {
                'symbol': symbol,
                'current_price': current_price,
                'pivot_point': pivot,
                'support_1': support_1,
                'support_2': support_2,
                'resistance_1': resistance_1,
                'resistance_2': resistance_2,
                'key_support': key_support,
                'key_resistance': key_resistance,
                'buy_zone_low': buy_zone_low,
                'buy_zone_high': buy_zone_high,
                'sell_zone_low': sell_zone_low,
                'sell_zone_high': sell_zone_high,
                'stop_loss': stop_loss,
                'target_1': target_1,
                'target_2': target_2,
                'volume_ratio': volume_ratio,
                'price_change_5min': price_change_5min,
                'price_change_1h': price_change_1h,
                'market_sentiment': sentiment,
                'data_source': live_data.get('data_source_used', 'MIXED'),
                'live_volume': live_data.get('volume', 0),
                'live_change_percent': live_data.get('change_percent', 0),
                'last_updated': datetime.now()
            }
            
            return levels
            
        except Exception as e:
            return {'error': f'Error calculating levels for {symbol}: {str(e)}'}
    
    def get_ai_intraday_analysis(self, symbol: str, levels: Dict[str, Any]) -> str:
        """Get enhanced AI analysis using multi-source data"""
        try:
            # Use the enhanced AI analysis from MultiDataSource
            stock_data = {
                'current_price': levels['current_price'],
                'change_percent': levels.get('live_change_percent', levels.get('price_change_1h', 0)),
                'volume': levels.get('live_volume', 0),
                'high': levels.get('resistance_1', levels['current_price'] * 1.02),
                'low': levels.get('support_1', levels['current_price'] * 0.98),
                'open': levels['current_price'],  # Approximation
                'data_source_used': levels.get('data_source', 'MIXED')
            }
            
            # Get enhanced AI analysis
            enhanced_analysis = self.data_source.get_enhanced_ai_analysis(symbol, stock_data, "intraday")
            
            # Add technical levels to the analysis
            levels_summary = f"""
            
            🎯 **CALCULATED LEVELS** (Updated: {datetime.now().strftime('%H:%M:%S')}):
            • **Buy Zone**: ₹{levels['buy_zone_low']:.2f} - ₹{levels['buy_zone_high']:.2f}
            • **Sell Zone**: ₹{levels['sell_zone_low']:.2f} - ₹{levels['sell_zone_high']:.2f}
            • **Support**: ₹{levels['support_1']:.2f} | ₹{levels['support_2']:.2f}
            • **Resistance**: ₹{levels['resistance_1']:.2f} | ₹{levels['resistance_2']:.2f}
            • **Pivot Point**: ₹{levels['pivot_point']:.2f}
            • **Stop Loss**: ₹{levels['stop_loss']:.2f}
            • **Target 1**: ₹{levels['target_1']:.2f}
            • **Target 2**: ₹{levels['target_2']:.2f}
            
            📊 **DATA SOURCE**: {levels.get('data_source', 'MIXED')}
            ⚡ **VOLUME**: {levels.get('live_volume', 0):,} | **SENTIMENT**: {levels['market_sentiment']}
            """
            
            return enhanced_analysis + levels_summary
            
        except Exception as e:
            # Fallback to basic analysis
            return f"""
            🚨 **BASIC ANALYSIS** (Data source: {levels.get('data_source', 'UNKNOWN')}):
            
            **Current Setup**: {symbol} at ₹{levels['current_price']:.2f}
            **Sentiment**: {levels['market_sentiment']}
            **Key Levels**: Support ₹{levels['support_1']:.2f} | Resistance ₹{levels['resistance_1']:.2f}
            
            **Strategy**: 
            - BUY above ₹{levels['buy_zone_high']:.2f} with target ₹{levels['target_1']:.2f}
            - SELL below ₹{levels['buy_zone_low']:.2f} with stop ₹{levels['stop_loss']:.2f}
            
            ⚠️ Enhanced AI analysis unavailable: {str(e)[:100]}
            """
    
    def save_intraday_levels(self, levels: Dict[str, Any]):
        """Save calculated levels to database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO intraday_levels (
                    stock_symbol, support_1, support_2, resistance_1, resistance_2,
                    pivot_point, buy_zone_low, buy_zone_high, sell_zone_low, sell_zone_high,
                    stop_loss, target_1, target_2, market_sentiment, last_updated
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                levels['symbol'],
                levels['support_1'],
                levels['support_2'],
                levels['resistance_1'],
                levels['resistance_2'],
                levels['pivot_point'],
                levels['buy_zone_low'],
                levels['buy_zone_high'],
                levels['sell_zone_low'],
                levels['sell_zone_high'],
                levels['stop_loss'],
                levels['target_1'],
                levels['target_2'],
                levels['market_sentiment'],
                levels['last_updated']
            ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"Error saving levels: {e}")
    
    def create_alert(self, symbol: str, alert_type: str, price: float, message: str, confidence: str = "HIGH"):
        """Create a new trading alert"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO live_alerts (
                    stock_symbol, alert_type, price, message, confidence_level
                ) VALUES (?, ?, ?, ?, ?)
            ''', (symbol, alert_type, price, message, confidence))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"Error creating alert: {e}")
    
    def get_active_alerts(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent active alerts"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            query = '''
                SELECT * FROM live_alerts 
                WHERE is_active = 1 
                ORDER BY timestamp DESC 
                LIMIT ?
            '''
            
            df = pd.read_sql_query(query, conn, params=[limit])
            conn.close()
            
            return df.to_dict('records')
            
        except Exception as e:
            return []
    
    def monitor_stock(self, symbol: str, duration_minutes: int = 60):
        """Monitor a single stock and generate alerts"""
        try:
            # Calculate initial levels
            levels = self.calculate_intraday_levels(symbol)
            if 'error' in levels:
                return
            
            # Save levels
            self.save_intraday_levels(levels)
            
            # Get AI analysis
            ai_analysis = self.get_ai_intraday_analysis(symbol, levels)
            
            # Create initial analysis alert
            self.create_alert(
                symbol, 
                "ANALYSIS", 
                levels['current_price'], 
                f"INTRADAY SETUP: {ai_analysis[:200]}...",
                "HIGH"
            )
            
            # Monitor for specific conditions
            self.check_trading_conditions(symbol, levels)
            
        except Exception as e:
            print(f"Error monitoring {symbol}: {e}")
    
    def check_trading_conditions(self, symbol: str, levels: Dict[str, Any]):
        """Check for specific trading conditions and create alerts"""
        current_price = levels['current_price']
        
        # Breakout alert
        if current_price >= levels['resistance_1']:
            message = f"🚀 BREAKOUT ALERT: {symbol} broke resistance at ₹{levels['resistance_1']:.2f}! Current: ₹{current_price:.2f}. Target: ₹{levels['target_2']:.2f}"
            self.create_alert(symbol, "BUY", current_price, message, "HIGH")
        
        # Breakdown alert
        elif current_price <= levels['support_1']:
            message = f"📉 BREAKDOWN ALERT: {symbol} broke support at ₹{levels['support_1']:.2f}! Current: ₹{current_price:.2f}. Consider exit or short."
            self.create_alert(symbol, "SELL", current_price, message, "HIGH")
        
        # Buy zone alert
        elif levels['buy_zone_low'] <= current_price <= levels['buy_zone_high']:
            message = f"💚 BUY ZONE: {symbol} in buy zone ₹{levels['buy_zone_low']:.2f}-₹{levels['buy_zone_high']:.2f}. Current: ₹{current_price:.2f}. SL: ₹{levels['stop_loss']:.2f}"
            self.create_alert(symbol, "BUY", current_price, message, "MEDIUM")
        
        # Sell zone alert
        elif levels['sell_zone_low'] <= current_price <= levels['sell_zone_high']:
            message = f"🔴 SELL ZONE: {symbol} in sell zone ₹{levels['sell_zone_low']:.2f}-₹{levels['sell_zone_high']:.2f}. Current: ₹{current_price:.2f}. Book profits!"
            self.create_alert(symbol, "SELL", current_price, message, "MEDIUM")
        
        # Volume spike alert
        if levels['volume_ratio'] > 2.0:
            message = f"📈 VOLUME SPIKE: {symbol} volume {levels['volume_ratio']:.1f}x normal! Price: ₹{current_price:.2f}. Big move expected!"
            self.create_alert(symbol, "WATCH", current_price, message, "HIGH")
    
    def start_monitoring(self, stocks: List[str]):
        """Start background monitoring of stocks"""
        self.monitored_stocks = {stock: True for stock in stocks}
        self.is_monitoring = True
        
        def monitor_loop():
            while self.is_monitoring:
                for symbol in list(self.monitored_stocks.keys()):
                    if self.monitored_stocks.get(symbol, False):
                        self.monitor_stock(symbol)
                
                # Wait 5 minutes before next check
                time.sleep(300)  # 5 minutes
        
        self.monitoring_thread = threading.Thread(target=monitor_loop, daemon=True)
        self.monitoring_thread.start()
    
    def stop_monitoring(self):
        """Stop background monitoring"""
        self.is_monitoring = False
        self.monitored_stocks = {}
    
    def get_current_levels(self, symbol: str) -> Dict[str, Any]:
        """Get current intraday levels for a stock"""
        levels = self.calculate_intraday_levels(symbol)
        if 'error' not in levels:
            ai_analysis = self.get_ai_intraday_analysis(symbol, levels)
            levels['ai_analysis'] = ai_analysis
            self.save_intraday_levels(levels)
        
        return levels
    
    def get_quick_analysis(self, symbol: str) -> str:
        """Get quick trading analysis"""
        levels = self.get_current_levels(symbol)
        
        if 'error' in levels:
            return f"❌ Unable to analyze {symbol} right now."
        
        sentiment_emoji = {"BULLISH": "🟢", "BEARISH": "🔴", "NEUTRAL": "🟡"}
        emoji = sentiment_emoji.get(levels['market_sentiment'], "🟡")
        
        return f"""
        {emoji} **{symbol}** - ₹{levels['current_price']:.2f}
        
        **📊 LEVELS:**
        • Buy Zone: ₹{levels['buy_zone_low']:.2f} - ₹{levels['buy_zone_high']:.2f}
        • Sell Zone: ₹{levels['sell_zone_low']:.2f} - ₹{levels['sell_zone_high']:.2f}
        • Support: ₹{levels['support_1']:.2f} | Resistance: ₹{levels['resistance_1']:.2f}
        
        **⚡ SIGNALS:**
        • Sentiment: {levels['market_sentiment']}
        • Volume: {levels['volume_ratio']:.1f}x normal
        • 1hr Change: {levels['price_change_1h']:.2f}%
        
        **🎯 TARGETS:** ₹{levels['target_1']:.2f} | ₹{levels['target_2']:.2f}
        **🛑 STOP LOSS:** ₹{levels['stop_loss']:.2f}
        """