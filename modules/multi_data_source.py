import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import yfinance as yf
import openai
import os
from typing import Dict, List, Any, Optional
import json
import time

class MultiDataSource:
    def __init__(self):
        # OpenAI setup with your key
        openai.api_type = "azure"
        openai.api_base = os.getenv("ENDPOINT_URL", "https://vfin.openai.azure.com/")
        openai.api_version = "2025-01-01-preview"
        openai.api_key = os.getenv("AZURE_OPENAI_API_KEY")
        self.deployment = os.getenv("DEPLOYMENT_NAME", "gpt-4.1")
        
        # Alternative data sources
        self.alpha_vantage_key = os.getenv("ALPHA_VANTAGE_KEY", "demo")  # Get free key from alphavantage.co
        self.polygon_key = os.getenv("POLYGON_KEY", "")  # Get from polygon.io
        self.fmp_key = os.getenv("FMP_KEY", "")  # Financial Modeling Prep
        
        # Indian stock market APIs
        self.nse_base_url = "https://www.nseindia.com/api"
        self.bse_base_url = "https://api.bseindia.com"
        
        # Headers for NSE API (they require proper headers)
        self.nse_headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        
        # Data source priority
        self.data_sources = ['yahoo', 'alpha_vantage', 'nse_direct', 'polygon']
    
    def get_nse_stock_data(self, symbol: str) -> Dict[str, Any]:
        """Get data directly from NSE API"""
        try:
            # NSE symbol format (remove .NS suffix)
            nse_symbol = symbol.replace('.NS', '').upper()
            
            # Get stock quote
            quote_url = f"{self.nse_base_url}/quote-equity?symbol={nse_symbol}"
            
            response = requests.get(quote_url, headers=self.nse_headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                price_info = data.get('priceInfo', {})
                
                return {
                    'symbol': symbol,
                    'current_price': price_info.get('lastPrice', 0),
                    'change': price_info.get('change', 0),
                    'change_percent': price_info.get('pChange', 0),
                    'open': price_info.get('open', 0),
                    'high': price_info.get('intraDayHighLow', {}).get('max', 0),
                    'low': price_info.get('intraDayHighLow', {}).get('min', 0),
                    'volume': price_info.get('totalTradedVolume', 0),
                    'market_cap': data.get('industryInfo', {}).get('macro', 0),
                    'pe_ratio': price_info.get('pe', 0),
                    'week_52_high': price_info.get('weekHighLow', {}).get('max', 0),
                    'week_52_low': price_info.get('weekHighLow', {}).get('min', 0),
                    'source': 'NSE_DIRECT'
                }
            else:
                return {'error': f'NSE API error: {response.status_code}'}
                
        except Exception as e:
            return {'error': f'NSE error: {str(e)}'}
    
    def get_alpha_vantage_data(self, symbol: str) -> Dict[str, Any]:
        """Get data from Alpha Vantage API"""
        try:
            # Alpha Vantage format
            av_symbol = f"{symbol.replace('.NS', '')}.BSE"  # Try BSE format
            
            # Global quote endpoint
            url = f"https://www.alphavantage.co/query"
            params = {
                'function': 'GLOBAL_QUOTE',
                'symbol': av_symbol,
                'apikey': self.alpha_vantage_key
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if 'Global Quote' in data:
                    quote = data['Global Quote']
                    
                    return {
                        'symbol': symbol,
                        'current_price': float(quote.get('05. price', 0)),
                        'change': float(quote.get('09. change', 0)),
                        'change_percent': float(quote.get('10. change percent', '0%').replace('%', '')),
                        'open': float(quote.get('02. open', 0)),
                        'high': float(quote.get('03. high', 0)),
                        'low': float(quote.get('04. low', 0)),
                        'volume': int(quote.get('06. volume', 0)),
                        'source': 'ALPHA_VANTAGE'
                    }
                else:
                    return {'error': 'No data in Alpha Vantage response'}
            else:
                return {'error': f'Alpha Vantage API error: {response.status_code}'}
                
        except Exception as e:
            return {'error': f'Alpha Vantage error: {str(e)}'}
    
    def get_polygon_data(self, symbol: str) -> Dict[str, Any]:
        """Get data from Polygon.io API"""
        try:
            if not self.polygon_key:
                return {'error': 'Polygon API key not configured'}
            
            # Polygon format
            polygon_symbol = symbol.replace('.NS', '')
            
            # Get last trade
            url = f"https://api.polygon.io/v2/last/trade/{polygon_symbol}"
            params = {'apiKey': self.polygon_key}
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get('status') == 'OK':
                    results = data.get('results', {})
                    
                    return {
                        'symbol': symbol,
                        'current_price': results.get('p', 0),
                        'volume': results.get('s', 0),
                        'timestamp': results.get('t', 0),
                        'source': 'POLYGON'
                    }
                else:
                    return {'error': 'Polygon API status not OK'}
            else:
                return {'error': f'Polygon API error: {response.status_code}'}
                
        except Exception as e:
            return {'error': f'Polygon error: {str(e)}'}
    
    def get_yahoo_data(self, symbol: str) -> Dict[str, Any]:
        """Get data from Yahoo Finance (fallback)"""
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period="2d")
            info = ticker.info
            
            if data.empty:
                return {'error': f'No Yahoo data for {symbol}'}
            
            current_price = data['Close'].iloc[-1]
            prev_price = data['Close'].iloc[-2] if len(data) >= 2 else current_price
            change_percent = ((current_price - prev_price) / prev_price) * 100
            
            return {
                'symbol': symbol,
                'current_price': current_price,
                'change_percent': change_percent,
                'open': data['Open'].iloc[-1],
                'high': data['High'].iloc[-1],
                'low': data['Low'].iloc[-1],
                'volume': data['Volume'].iloc[-1],
                'market_cap': info.get('marketCap', 0),
                'pe_ratio': info.get('trailingPE', 0),
                'week_52_high': info.get('fiftyTwoWeekHigh', 0),
                'week_52_low': info.get('fiftyTwoWeekLow', 0),
                'source': 'YAHOO'
            }
            
        except Exception as e:
            return {'error': f'Yahoo error: {str(e)}'}
    
    def get_robust_stock_data(self, symbol: str, max_attempts: int = 3) -> Dict[str, Any]:
        """Get stock data from multiple sources with fallback"""
        
        # Ensure proper format
        if not symbol.endswith('.NS') and not symbol.endswith('.BO'):
            symbol = f"{symbol}.NS"
        
        errors = []
        
        # Try each data source in priority order
        data_methods = {
            'nse_direct': self.get_nse_stock_data,
            'yahoo': self.get_yahoo_data,
            'alpha_vantage': self.get_alpha_vantage_data,
            'polygon': self.get_polygon_data
        }
        
        for source in self.data_sources:
            try:
                if source in data_methods:
                    print(f"Trying {source.upper()} for {symbol}...")
                    
                    result = data_methods[source](symbol)
                    
                    if 'error' not in result and result.get('current_price', 0) > 0:
                        print(f"✅ Success with {source.upper()}")
                        result['data_source_used'] = source.upper()
                        result['fetch_time'] = datetime.now().isoformat()
                        return result
                    else:
                        error_msg = result.get('error', f'{source} returned invalid data')
                        errors.append(f"{source}: {error_msg}")
                        print(f"❌ {source.upper()} failed: {error_msg}")
                
                # Small delay between attempts
                time.sleep(0.5)
                
            except Exception as e:
                error_msg = f"{source} exception: {str(e)}"
                errors.append(error_msg)
                print(f"❌ {source.upper()} exception: {str(e)}")
                continue
        
        # If all sources fail, return error summary
        return {
            'error': f'All data sources failed for {symbol}',
            'detailed_errors': errors,
            'attempted_sources': self.data_sources
        }
    
    def get_enhanced_ai_analysis(self, symbol: str, stock_data: Dict[str, Any], analysis_type: str = "intraday") -> str:
        """Get enhanced AI analysis using ChatGPT with robust data"""
        try:
            # Prepare comprehensive data for AI
            data_source = stock_data.get('data_source_used', 'UNKNOWN')
            current_price = stock_data.get('current_price', 0)
            change_percent = stock_data.get('change_percent', 0)
            volume = stock_data.get('volume', 0)
            
            # Create detailed prompt based on analysis type
            if analysis_type == "intraday":
                prompt = f"""
                URGENT INTRADAY TRADING ANALYSIS for {symbol}:
                
                LIVE DATA (Source: {data_source}):
                - Current Price: ₹{current_price:.2f}
                - Change Today: {change_percent:.2f}%
                - Volume: {volume:,}
                - High: ₹{stock_data.get('high', 0):.2f}
                - Low: ₹{stock_data.get('low', 0):.2f}
                - Open: ₹{stock_data.get('open', 0):.2f}
                
                PROVIDE AGGRESSIVE INTRADAY STRATEGY:
                
                1. **IMMEDIATE ACTION**: BUY/SELL/WAIT (be decisive!)
                2. **EXACT ENTRY PRICE**: ₹X.XX (specific level)
                3. **STOP LOSS**: ₹X.XX (max 2% risk)
                4. **TARGET 1**: ₹X.XX (2-3% profit)
                5. **TARGET 2**: ₹X.XX (5-7% profit)
                6. **TIMEFRAME**: Next 1-4 hours
                7. **CONFIDENCE**: 1-10 (how sure are you?)
                8. **KEY CATALYST**: What will drive the move?
                9. **VOLUME ANALYSIS**: Is current volume supporting the move?
                10. **RISK WARNING**: What could go wrong?
                
                Context: This is for AGGRESSIVE traders who want 1-week maximum holding.
                Be BOLD with your recommendations but honest about risks.
                Focus on MOMENTUM and BREAKOUTS.
                """
                
            elif analysis_type == "swing":
                prompt = f"""
                SWING TRADING ANALYSIS for {symbol} (1-7 days):
                
                ROBUST DATA (Source: {data_source}):
                - Price: ₹{current_price:.2f} ({change_percent:+.2f}%)
                - Volume: {volume:,}
                - 52W High: ₹{stock_data.get('week_52_high', 0):.2f}
                - 52W Low: ₹{stock_data.get('week_52_low', 0):.2f}
                - Market Cap: {stock_data.get('market_cap', 'N/A')}
                - P/E Ratio: {stock_data.get('pe_ratio', 'N/A')}
                
                PROVIDE 1-WEEK SWING STRATEGY:
                
                1. **SWING RECOMMENDATION**: Strong Buy/Buy/Hold/Sell
                2. **ENTRY ZONE**: ₹X.XX - ₹X.XX
                3. **STOP LOSS**: ₹X.XX (3-5% max)
                4. **TARGET 1**: ₹X.XX (Week 1)
                5. **TARGET 2**: ₹X.XX (Stretch target)
                6. **HOLDING PERIOD**: X days
                7. **CATALYSTS**: News/events that could drive price
                8. **TECHNICAL SETUP**: Support/resistance levels
                9. **RISK FACTORS**: What could cause losses
                10. **POSITION SIZE**: % of portfolio recommended
                
                Focus on MOMENTUM, NEWS CATALYSTS, and TECHNICAL BREAKOUTS.
                """
            
            else:  # general analysis
                prompt = f"""
                COMPREHENSIVE STOCK ANALYSIS for {symbol}:
                
                REAL-TIME DATA (Source: {data_source}):
                - Current Price: ₹{current_price:.2f}
                - Today's Move: {change_percent:+.2f}%
                - Trading Volume: {volume:,}
                - Day Range: ₹{stock_data.get('low', 0):.2f} - ₹{stock_data.get('high', 0):.2f}
                
                PROVIDE EXPERT ANALYSIS:
                
                1. **OVERALL RECOMMENDATION**: Strong Buy/Buy/Hold/Sell/Strong Sell
                2. **PRICE TARGETS**: Short-term and medium-term
                3. **KEY STRENGTHS**: Why this stock could rise
                4. **MAJOR RISKS**: What could cause it to fall
                5. **TECHNICAL OUTLOOK**: Chart patterns and indicators
                6. **FUNDAMENTAL VIEW**: Business and financial health
                7. **MARKET SENTIMENT**: Current investor mood
                8. **NEWS IMPACT**: Recent developments affecting price
                9. **COMPETITIVE POSITION**: Vs peers in sector
                10. **INVESTMENT THESIS**: Why buy/sell this stock now
                
                Be specific, actionable, and honest about both opportunities and risks.
                """
            
            # Generate AI response
            response = openai.ChatCompletion.create(
                engine=self.deployment,
                messages=[
                    {
                        "role": "system", 
                        "content": "You are an elite Indian stock market expert with 20+ years experience. You have access to real-time data from multiple sources. Provide specific, actionable trading advice with exact price levels. Be bold but honest about risks."
                    },
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.4,
                presence_penalty=0.1
            )
            
            ai_analysis = response.choices[0].message.content
            
            # Add data source info
            analysis_header = f"📊 **LIVE ANALYSIS** (Data: {data_source}) | Updated: {datetime.now().strftime('%H:%M:%S')}\n\n"
            
            return analysis_header + ai_analysis
            
        except Exception as e:
            return f"AI analysis temporarily unavailable. Using {stock_data.get('data_source_used', 'multiple')} data sources: Price ₹{stock_data.get('current_price', 0):.2f} ({stock_data.get('change_percent', 0):+.2f}%). Error: {str(e)[:100]}"
    
    def get_market_sentiment(self, symbols: List[str]) -> Dict[str, Any]:
        """Get overall market sentiment from multiple stocks"""
        sentiment_data = {
            'bullish_count': 0,
            'bearish_count': 0,
            'neutral_count': 0,
            'avg_change': 0,
            'high_volume_stocks': [],
            'top_gainers': [],
            'top_losers': []
        }
        
        total_change = 0
        valid_stocks = 0
        
        for symbol in symbols:
            try:
                data = self.get_robust_stock_data(symbol)
                
                if 'error' not in data:
                    change = data.get('change_percent', 0)
                    volume_ratio = 1.0  # Placeholder
                    
                    total_change += change
                    valid_stocks += 1
                    
                    # Classify sentiment
                    if change > 1:
                        sentiment_data['bullish_count'] += 1
                        if change > 3:
                            sentiment_data['top_gainers'].append({
                                'symbol': symbol,
                                'change': change,
                                'price': data.get('current_price', 0)
                            })
                    elif change < -1:
                        sentiment_data['bearish_count'] += 1
                        if change < -3:
                            sentiment_data['top_losers'].append({
                                'symbol': symbol,
                                'change': change,
                                'price': data.get('current_price', 0)
                            })
                    else:
                        sentiment_data['neutral_count'] += 1
                    
                    # Check for high volume (placeholder logic)
                    if data.get('volume', 0) > 1000000:  # 10L+ volume
                        sentiment_data['high_volume_stocks'].append({
                            'symbol': symbol,
                            'volume': data.get('volume', 0),
                            'change': change
                        })
                
            except Exception as e:
                continue
        
        if valid_stocks > 0:
            sentiment_data['avg_change'] = total_change / valid_stocks
        
        # Sort lists
        sentiment_data['top_gainers'].sort(key=lambda x: x['change'], reverse=True)
        sentiment_data['top_losers'].sort(key=lambda x: x['change'])
        sentiment_data['high_volume_stocks'].sort(key=lambda x: x['volume'], reverse=True)
        
        return sentiment_data

# Usage example and testing
def test_data_sources():
    """Test multiple data sources"""
    multi_source = MultiDataSource()
    
    test_stocks = ["RELIANCE", "TCS", "KPITTECH"]
    
    for stock in test_stocks:
        print(f"\n=== Testing {stock} ===")
        data = multi_source.get_robust_stock_data(stock)
        
        if 'error' not in data:
            print(f"✅ Success: ₹{data['current_price']:.2f} ({data['change_percent']:+.2f}%) via {data['data_source_used']}")
            
            # Get AI analysis
            analysis = multi_source.get_enhanced_ai_analysis(stock, data, "intraday")
            print(f"AI Analysis Preview: {analysis[:200]}...")
        else:
            print(f"❌ Failed: {data['error']}")

if __name__ == "__main__":
    test_data_sources()