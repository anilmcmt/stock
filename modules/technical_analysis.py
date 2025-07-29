import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
from typing import Dict, Any
# import talib  # Removed for compatibility

class TechnicalAnalyzer:
    def __init__(self):
        self.indicators = {}
    
    def get_stock_data(self, symbol: str, period: str = "3mo") -> pd.DataFrame:
        """Fetch detailed stock data for technical analysis"""
        try:
            # Add .NS suffix for Indian stocks if not present
            if not symbol.endswith('.NS') and not symbol.endswith('.BO'):
                symbol = f"{symbol}.NS"
            
            stock = yf.Ticker(symbol)
            data = stock.history(period=period)
            return data
        except Exception as e:
            print(f"Error fetching data for {symbol}: {e}")
            return pd.DataFrame()
    
    def calculate_rsi(self, data: pd.Series, window: int = 14) -> pd.Series:
        """Calculate Relative Strength Index"""
        delta = data.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def calculate_macd(self, data: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> Dict[str, pd.Series]:
        """Calculate MACD indicators"""
        exp1 = data.ewm(span=fast).mean()
        exp2 = data.ewm(span=slow).mean()
        macd = exp1 - exp2
        macd_signal = macd.ewm(span=signal).mean()
        macd_histogram = macd - macd_signal
        
        return {
            'macd': macd,
            'signal': macd_signal,
            'histogram': macd_histogram
        }
    
    def calculate_bollinger_bands(self, data: pd.Series, window: int = 20, num_std: float = 2) -> Dict[str, pd.Series]:
        """Calculate Bollinger Bands"""
        rolling_mean = data.rolling(window=window).mean()
        rolling_std = data.rolling(window=window).std()
        
        upper_band = rolling_mean + (rolling_std * num_std)
        lower_band = rolling_mean - (rolling_std * num_std)
        
        return {
            'upper': upper_band,
            'middle': rolling_mean,
            'lower': lower_band
        }
    
    def calculate_support_resistance(self, data: pd.DataFrame) -> Dict[str, float]:
        """Calculate support and resistance levels"""
        highs = data['High'].rolling(window=20).max()
        lows = data['Low'].rolling(window=20).min()
        
        # Find recent support and resistance
        recent_high = highs.tail(10).max()
        recent_low = lows.tail(10).min()
        
        # Calculate pivot points
        high = data['High'].iloc[-1]
        low = data['Low'].iloc[-1]
        close = data['Close'].iloc[-1]
        
        pivot = (high + low + close) / 3
        resistance_1 = 2 * pivot - low
        support_1 = 2 * pivot - high
        
        return {
            'support': min(support_1, recent_low),
            'resistance': max(resistance_1, recent_high),
            'pivot': pivot
        }
    
    def calculate_moving_averages(self, data: pd.Series) -> Dict[str, pd.Series]:
        """Calculate various moving averages"""
        return {
            'sma_20': data.rolling(window=20).mean(),
            'sma_50': data.rolling(window=50).mean(),
            'ema_12': data.ewm(span=12).mean(),
            'ema_26': data.ewm(span=26).mean()
        }
    
    def generate_signals(self, data: pd.DataFrame, indicators: Dict[str, Any]) -> str:
        """Generate trading signals based on technical indicators"""
        signals = []
        current_price = data['Close'].iloc[-1]
        
        # RSI signals
        rsi = indicators['rsi'].iloc[-1]
        if rsi > 70:
            signals.append("RSI indicates overbought conditions - potential sell signal")
        elif rsi < 30:
            signals.append("RSI indicates oversold conditions - potential buy signal")
        else:
            signals.append(f"RSI at {rsi:.1f} shows neutral momentum")
        
        # MACD signals
        macd_current = indicators['macd']['macd'].iloc[-1]
        signal_current = indicators['macd']['signal'].iloc[-1]
        
        if macd_current > signal_current:
            if indicators['macd']['macd'].iloc[-2] <= indicators['macd']['signal'].iloc[-2]:
                signals.append("MACD bullish crossover - buy signal")
            else:
                signals.append("MACD above signal line - bullish momentum")
        else:
            if indicators['macd']['macd'].iloc[-2] >= indicators['macd']['signal'].iloc[-2]:
                signals.append("MACD bearish crossover - sell signal")
            else:
                signals.append("MACD below signal line - bearish momentum")
        
        # Bollinger Bands signals
        bb_upper = indicators['bollinger']['upper'].iloc[-1]
        bb_lower = indicators['bollinger']['lower'].iloc[-1]
        bb_middle = indicators['bollinger']['middle'].iloc[-1]
        
        if current_price >= bb_upper:
            signals.append("Price touching upper Bollinger Band - potential reversal")
        elif current_price <= bb_lower:
            signals.append("Price touching lower Bollinger Band - potential bounce")
        elif current_price > bb_middle:
            signals.append("Price above Bollinger Band middle - bullish trend")
        else:
            signals.append("Price below Bollinger Band middle - bearish trend")
        
        # Moving average signals
        sma_20 = indicators['moving_averages']['sma_20'].iloc[-1]
        sma_50 = indicators['moving_averages']['sma_50'].iloc[-1]
        
        if current_price > sma_20 > sma_50:
            signals.append("Price above both MAs - strong uptrend")
        elif current_price > sma_20:
            signals.append("Price above 20-day MA - short-term bullish")
        elif current_price < sma_20 < sma_50:
            signals.append("Price below both MAs - strong downtrend")
        else:
            signals.append("Mixed MA signals - sideways trend")
        
        return " | ".join(signals)
    
    def create_technical_chart(self, data: pd.DataFrame, indicators: Dict[str, Any], symbol: str) -> go.Figure:
        """Create comprehensive technical analysis chart"""
        fig = make_subplots(
            rows=4, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.03,
            subplot_titles=(f'{symbol} - Price & Volume', 'RSI', 'MACD', 'Volume'),
            row_heights=[0.5, 0.2, 0.2, 0.1]
        )
        
        # Candlestick chart
        fig.add_trace(
            go.Candlestick(
                x=data.index,
                open=data['Open'],
                high=data['High'],
                low=data['Low'],
                close=data['Close'],
                name='Price'
            ),
            row=1, col=1
        )
        
        # Bollinger Bands
        fig.add_trace(
            go.Scatter(
                x=data.index,
                y=indicators['bollinger']['upper'],
                line=dict(color='gray', width=1),
                name='BB Upper',
                showlegend=False
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                x=data.index,
                y=indicators['bollinger']['middle'],
                line=dict(color='blue', width=1),
                name='BB Middle (SMA20)'
            ),
            row=1, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                x=data.index,
                y=indicators['bollinger']['lower'],
                line=dict(color='gray', width=1),
                name='BB Lower',
                fill='tonexty',
                fillcolor='rgba(0,100,80,0.1)',
                showlegend=False
            ),
            row=1, col=1
        )
        
        # Moving Averages
        fig.add_trace(
            go.Scatter(
                x=data.index,
                y=indicators['moving_averages']['sma_50'],
                line=dict(color='orange', width=2),
                name='SMA 50'
            ),
            row=1, col=1
        )
        
        # Support and Resistance lines
        support_level = indicators['support_resistance']['support']
        resistance_level = indicators['support_resistance']['resistance']
        
        fig.add_hline(
            y=support_level, line_dash="dash", line_color="green",
            annotation_text=f"Support: ₹{support_level:.2f}",
            row=1, col=1
        )
        
        fig.add_hline(
            y=resistance_level, line_dash="dash", line_color="red",
            annotation_text=f"Resistance: ₹{resistance_level:.2f}",
            row=1, col=1
        )
        
        # RSI
        fig.add_trace(
            go.Scatter(
                x=data.index,
                y=indicators['rsi'],
                line=dict(color='purple', width=2),
                name='RSI'
            ),
            row=2, col=1
        )
        
        fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)
        fig.add_hline(y=50, line_dash="dot", line_color="gray", row=2, col=1)
        
        # MACD
        fig.add_trace(
            go.Scatter(
                x=data.index,
                y=indicators['macd']['macd'],
                line=dict(color='blue', width=2),
                name='MACD'
            ),
            row=3, col=1
        )
        
        fig.add_trace(
            go.Scatter(
                x=data.index,
                y=indicators['macd']['signal'],
                line=dict(color='red', width=2),
                name='Signal'
            ),
            row=3, col=1
        )
        
        fig.add_trace(
            go.Bar(
                x=data.index,
                y=indicators['macd']['histogram'],
                name='MACD Histogram',
                marker_color='gray'
            ),
            row=3, col=1
        )
        
        # Volume
        fig.add_trace(
            go.Bar(
                x=data.index,
                y=data['Volume'],
                name='Volume',
                marker_color='lightblue'
            ),
            row=4, col=1
        )
        
        fig.update_layout(
            title=f'{symbol} - Technical Analysis',
            xaxis_rangeslider_visible=False,
            height=800,
            showlegend=True
        )
        
        return fig
    
    def analyze_stock(self, symbol: str) -> Dict[str, Any]:
        """Perform comprehensive technical analysis"""
        # Get stock data
        data = self.get_stock_data(symbol)
        
        if data.empty:
            return {'error': f'Could not fetch data for {symbol}'}
        
        # Calculate all indicators
        indicators = {}
        
        # RSI
        indicators['rsi'] = self.calculate_rsi(data['Close'])
        
        # MACD
        indicators['macd'] = self.calculate_macd(data['Close'])
        
        # Bollinger Bands
        indicators['bollinger'] = self.calculate_bollinger_bands(data['Close'])
        
        # Moving Averages
        indicators['moving_averages'] = self.calculate_moving_averages(data['Close'])
        
        # Support and Resistance
        indicators['support_resistance'] = self.calculate_support_resistance(data)
        
        # Generate trading signals
        signals_summary = self.generate_signals(data, indicators)
        
        # Create chart
        chart = self.create_technical_chart(data, indicators, symbol)
        
        # Prepare analysis results
        analysis = {
            'symbol': symbol,
            'current_price': data['Close'].iloc[-1],
            'rsi': indicators['rsi'].iloc[-1],
            'macd': indicators['macd']['macd'].iloc[-1],
            'macd_signal': 'Bullish' if indicators['macd']['macd'].iloc[-1] > indicators['macd']['signal'].iloc[-1] else 'Bearish',
            'support': indicators['support_resistance']['support'],
            'resistance': indicators['support_resistance']['resistance'],
            'pivot': indicators['support_resistance']['pivot'],
            'volume': data['Volume'].iloc[-1],
            'chart': chart,
            'summary': signals_summary,
            'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        return analysis