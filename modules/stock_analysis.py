import os
import requests
import pandas as pd
import yfinance as yf
import openai
import json
from datetime import datetime, timedelta
import numpy as np
from typing import List, Dict, Any
from .recommendation_memory import RecommendationMemory, convert_stock_recommendation_to_memory_format

class StockAnalyzer:
    def __init__(self):
        openai.api_type = "azure"
        openai.api_base = os.getenv("ENDPOINT_URL", "https://vfin.openai.azure.com/")
        openai.api_version = "2025-01-01-preview"
        openai.api_key = os.getenv("AZURE_OPENAI_API_KEY")
        self.deployment = os.getenv("DEPLOYMENT_NAME", "gpt-4.1")
        
        # Initialize recommendation memory
        self.memory = RecommendationMemory()
        
        # Top Indian stocks to analyze
        self.indian_stocks = [
            "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "ICICIBANK.NS", "HINDUNILVR.NS",
            "INFY.NS", "ITC.NS", "SBIN.NS", "BHARTIARTL.NS", "KOTAKBANK.NS",
            "LT.NS", "ASIANPAINT.NS", "AXISBANK.NS", "MARUTI.NS", "SUNPHARMA.NS",
            "ULTRACEMCO.NS", "TITAN.NS", "NESTLEIND.NS", "WIPRO.NS", "TECHM.NS",
            "HCLTECH.NS", "POWERGRID.NS", "NTPC.NS", "ONGC.NS", "BAJFINANCE.NS",
            "M&M.NS", "TATASTEEL.NS", "ADANIPORTS.NS", "JSWSTEEL.NS", "HINDALCO.NS"
        ]
    
    def get_stock_data(self, symbol: str, period: str = "1mo") -> pd.DataFrame:
        """Fetch stock data from Yahoo Finance"""
        try:
            stock = yf.Ticker(symbol)
            data = stock.history(period=period)
            return data
        except Exception as e:
            print(f"Error fetching data for {symbol}: {e}")
            return pd.DataFrame()
    
    def calculate_technical_indicators(self, data: pd.DataFrame) -> Dict[str, float]:
        """Calculate basic technical indicators"""
        if data.empty:
            return {}
        
        # RSI calculation
        delta = data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        # Moving averages
        sma_20 = data['Close'].rolling(window=20).mean()
        sma_50 = data['Close'].rolling(window=50).mean()
        
        # MACD
        exp1 = data['Close'].ewm(span=12).mean()
        exp2 = data['Close'].ewm(span=26).mean()
        macd = exp1 - exp2
        signal = macd.ewm(span=9).mean()
        
        return {
            'rsi': rsi.iloc[-1] if not rsi.empty else 50,
            'sma_20': sma_20.iloc[-1] if not sma_20.empty else data['Close'].iloc[-1],
            'sma_50': sma_50.iloc[-1] if not sma_50.empty else data['Close'].iloc[-1],
            'macd': macd.iloc[-1] if not macd.empty else 0,
            'signal': signal.iloc[-1] if not signal.empty else 0,
            'current_price': data['Close'].iloc[-1],
            'volume': data['Volume'].iloc[-1],
            'high_52w': data['High'].max(),
            'low_52w': data['Low'].min()
        }
    
    def get_ai_analysis(self, stock_data: Dict[str, Any]) -> str:
        """Get AI analysis from Azure OpenAI"""
        try:
            prompt = f"""
            As an expert Indian stock market analyst, provide a comprehensive analysis for this stock:
            
            Stock: {stock_data['symbol']}
            Current Price: ₹{stock_data['current_price']:.2f}
            RSI: {stock_data['rsi']:.2f}
            MACD: {stock_data['macd']:.4f}
            20-day SMA: ₹{stock_data['sma_20']:.2f}
            50-day SMA: ₹{stock_data['sma_50']:.2f}
            52-week High: ₹{stock_data['high_52w']:.2f}
            52-week Low: ₹{stock_data['low_52w']:.2f}
            Volume: {stock_data['volume']:,.0f}
            
            Please provide:
            1. Investment recommendation (Strong Buy/Buy/Hold/Sell/Strong Sell)
            2. Target price for 1 week
            3. Key reasons for recommendation
            4. Risk factors to consider
            5. Overall confidence score (1-100)
            
            Focus on technical analysis, market sentiment, and recent performance.
            Keep the analysis concise but informative (max 200 words).
            """
            
            response = openai.ChatCompletion.create(
                engine=self.deployment,
                messages=[
                    {"role": "system", "content": "You are an expert Indian stock market analyst with deep knowledge of NSE/BSE stocks, technical analysis, and market trends."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.3
            )
            
            return response.choices[0].message.content
        except Exception as e:
            return f"AI analysis temporarily unavailable. Technical indicators suggest: RSI at {stock_data['rsi']:.1f} indicates {'overbought' if stock_data['rsi'] > 70 else 'oversold' if stock_data['rsi'] < 30 else 'neutral'} conditions."
    
    def calculate_ai_score(self, technical_data: Dict[str, float]) -> int:
        """Calculate a simple AI score based on technical indicators"""
        score = 50  # Base score
        
        # RSI scoring
        rsi = technical_data.get('rsi', 50)
        if 30 < rsi < 70:
            score += 10
        elif rsi < 30:
            score += 15  # Oversold - potential buy
        elif rsi > 70:
            score -= 10  # Overbought
        
        # MACD scoring
        macd = technical_data.get('macd', 0)
        signal = technical_data.get('signal', 0)
        if macd > signal:
            score += 10
        else:
            score -= 5
        
        # Moving average scoring
        current_price = technical_data.get('current_price', 0)
        sma_20 = technical_data.get('sma_20', 0)
        sma_50 = technical_data.get('sma_50', 0)
        
        if current_price > sma_20 > sma_50:
            score += 15  # Strong uptrend
        elif current_price > sma_20:
            score += 10
        elif current_price < sma_20:
            score -= 10
        
        return max(0, min(100, score))
    
    def get_recommendations(self, amount: int = 50000, risk_level: str = "moderate", horizon: str = "1 Week") -> List[Dict[str, Any]]:
        """Get top stock recommendations based on AI analysis"""
        recommendations = []
        
        # Select stocks based on risk level
        if risk_level == "conservative":
            stock_list = self.indian_stocks[:15]  # Large cap stocks
        elif risk_level == "aggressive":
            stock_list = self.indian_stocks[10:]  # Include more volatile stocks
        else:
            stock_list = self.indian_stocks[:20]  # Mix of large and mid cap
        
        for symbol in stock_list[:10]:  # Analyze top 10 stocks
            try:
                # Get stock data
                data = self.get_stock_data(symbol)
                if data.empty:
                    continue
                
                # Calculate technical indicators
                tech_indicators = self.calculate_technical_indicators(data)
                tech_indicators['symbol'] = symbol
                
                # Get AI analysis
                ai_analysis = self.get_ai_analysis(tech_indicators)
                
                # Calculate AI score
                ai_score = self.calculate_ai_score(tech_indicators)
                
                # Determine recommendation
                if ai_score >= 80:
                    recommendation = "Strong Buy"
                elif ai_score >= 65:
                    recommendation = "Buy"
                elif ai_score >= 50:
                    recommendation = "Hold"
                elif ai_score >= 35:
                    recommendation = "Sell"
                else:
                    recommendation = "Strong Sell"
                
                # Calculate target price (simple projection)
                current_price = tech_indicators['current_price']
                if horizon == "1 Week":
                    target_multiplier = 1.02 if ai_score > 60 else 0.98
                else:
                    target_multiplier = 1.05 if ai_score > 60 else 0.95
                
                target_price = current_price * target_multiplier
                upside_percent = ((target_price - current_price) / current_price) * 100
                
                # Get company name
                try:
                    ticker = yf.Ticker(symbol)
                    company_name = ticker.info.get('longName', symbol.replace('.NS', ''))
                except:
                    company_name = symbol.replace('.NS', '')
                
                # Prepare chart data
                chart_data = {
                    'date': data.index.tolist(),
                    'open': data['Open'].tolist(),
                    'high': data['High'].tolist(),
                    'low': data['Low'].tolist(),
                    'close': data['Close'].tolist()
                }
                
                # Calculate change percent safely
                if len(data) >= 2:
                    change_percent = ((current_price - data['Close'].iloc[-2]) / data['Close'].iloc[-2]) * 100
                else:
                    change_percent = 0
                
                stock_rec = {
                    'symbol': symbol.replace('.NS', ''),
                    'company_name': company_name,
                    'current_price': current_price,
                    'target_price': target_price,
                    'upside_percent': upside_percent,
                    'change_percent': change_percent,
                    'ai_score': ai_score,
                    'recommendation': recommendation,
                    'analysis': ai_analysis,
                    'chart_data': chart_data,
                    'volume': tech_indicators['volume'],
                    'rsi': tech_indicators['rsi']
                }
                
                recommendations.append(stock_rec)
                
            except Exception as e:
                print(f"Error analyzing {symbol}: {e}")
                continue
        
        # Sort by AI score
        recommendations.sort(key=lambda x: x['ai_score'], reverse=True)
        
        # Save recommendations to memory
        for rec in recommendations[:7]:
            try:
                memory_format = convert_stock_recommendation_to_memory_format(rec)
                rec_id = self.memory.save_recommendation(memory_format)
                rec['recommendation_id'] = rec_id
            except Exception as e:
                print(f"Error saving recommendation for {rec['symbol']}: {e}")
        
        return recommendations[:7]  # Return top 7 recommendations