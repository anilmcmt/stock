import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Any
import openai
import os

class HighRiskStockAnalyzer:
    def __init__(self):
        openai.api_type = "azure"
        openai.api_base = os.getenv("ENDPOINT_URL", "https://vfin.openai.azure.com/")
        openai.api_version = "2025-01-01-preview"
        openai.api_key = os.getenv("AZURE_OPENAI_API_KEY")
        self.deployment = os.getenv("DEPLOYMENT_NAME", "gpt-4.1")
        
        # High-risk, high-reward Indian stocks
        self.high_risk_stocks = {
            # Small & Mid Cap Stocks
            'SMALLCAP': [
                "DIXON.NS", "AMBER.NS", "CERA.NS", "LALPATHLAB.NS", "METROPOLIS.NS",
                "THYROCARE.NS", "KPITTECH.NS", "MINDTREE.NS", "MPHASIS.NS", "PERSISTENT.NS"
            ],
            
            # Volatile Large Caps
            'VOLATILE_LARGECAP': [
                "ADANIPORTS.NS", "ADANIGREEN.NS", "ADANITRANS.NS", "VEDL.NS", 
                "TATASTEEL.NS", "JSWSTEEL.NS", "SAIL.NS", "COALINDIA.NS"
            ],
            
            # Growth/Tech Stocks
            'GROWTH_TECH': [
                "NAUKRI.NS", "ZOMATO.NS", "PAYTM.NS", "PNB.NS", "POLICYBZR.NS",
                "EASEMYTRIP.NS", "INDIAMART.NS", "JUSTDIAL.NS", "IRCTC.NS"
            ],
            
            # Penny Stocks (Be very careful!)
            'PENNY_STOCKS': [
                "RPOWER.NS", "YESBANK.NS", "SUZLON.NS", "RELCAPITAL.NS", 
                "JETAIRWAYS.NS", "BHARTIHEXA.NS", "VAKRANGEE.NS"
            ],
            
            # Commodity/Cyclical
            'COMMODITY': [
                "HINDALCO.NS", "NATIONALUM.NS", "JINDALSTEL.NS", "NMDC.NS",
                "MOIL.NS", "RATNAMANI.NS", "APL.NS"
            ],
            
            # Banking/NBFC (High Beta)
            'HIGH_BETA_FINANCE': [
                "RBLBANK.NS", "FEDERALBNK.NS", "IDFCFIRSTB.NS", "BANKINDIA.NS",
                "CANBK.NS", "PNB.NS", "IOB.NS", "UNIONBANK.NS"
            ]
        }
    
    def calculate_risk_metrics(self, data: pd.DataFrame) -> Dict[str, float]:
        """Calculate high-risk specific metrics"""
        if data.empty:
            return {}
        
        # Calculate volatility (higher is riskier)
        returns = data['Close'].pct_change().dropna()
        volatility = returns.std() * np.sqrt(252) * 100  # Annualized volatility
        
        # Calculate Beta (against NIFTY 50)
        try:
            nifty = yf.Ticker("^NSEI")
            nifty_data = nifty.history(period="1y")
            nifty_returns = nifty_data['Close'].pct_change().dropna()
            
            # Align dates
            common_dates = returns.index.intersection(nifty_returns.index)
            if len(common_dates) > 50:
                stock_aligned = returns.loc[common_dates]
                nifty_aligned = nifty_returns.loc[common_dates]
                beta = np.cov(stock_aligned, nifty_aligned)[0][1] / np.var(nifty_aligned)
            else:
                beta = 1.0
        except:
            beta = 1.0
        
        # Maximum drawdown
        cumulative = (1 + returns).cumprod()
        peak = cumulative.expanding(min_periods=1).max()
        drawdown = (cumulative - peak) / peak
        max_drawdown = drawdown.min() * 100
        
        # Price momentum
        current_price = data['Close'].iloc[-1]
        price_52w_high = data['High'].rolling(252).max().iloc[-1]
        price_52w_low = data['Low'].rolling(252).min().iloc[-1]
        
        # Position relative to 52-week range
        price_position = ((current_price - price_52w_low) / (price_52w_high - price_52w_low)) * 100
        
        # Recent momentum (3-month)
        three_month_return = ((current_price - data['Close'].iloc[-63]) / data['Close'].iloc[-63]) * 100 if len(data) >= 63 else 0
        
        return {
            'volatility': volatility,
            'beta': beta,
            'max_drawdown': max_drawdown,
            'price_position_52w': price_position,
            'three_month_return': three_month_return,
            'current_price': current_price,
            'avg_volume': data['Volume'].tail(20).mean()
        }
    
    def get_high_risk_ai_analysis(self, stock_symbol: str, metrics: Dict[str, float]) -> str:
        """Get AI analysis specifically for high-risk investors"""
        try:
            prompt = f"""
            As an expert in high-risk, high-reward investing, analyze this Indian stock for an AGGRESSIVE investor:
            
            Stock: {stock_symbol}
            Current Price: ₹{metrics.get('current_price', 0):.2f}
            Volatility: {metrics.get('volatility', 0):.1f}% (Higher = More Opportunity)
            Beta: {metrics.get('beta', 1):.2f} (vs NIFTY)
            Max Drawdown: {metrics.get('max_drawdown', 0):.1f}%
            3-Month Return: {metrics.get('three_month_return', 0):.1f}%
            52W Position: {metrics.get('price_position_52w', 50):.1f}%
            
            For HIGH-RISK investors, provide:
            1. AGGRESSIVE recommendation (STRONG BUY/BUY/SELL/AVOID)
            2. Target price for 2-4 weeks (be bold!)
            3. Key catalysts that could drive 20%+ moves
            4. Risk factors that could cause major losses
            5. Position sizing advice for aggressive portfolio
            6. Entry and exit strategy
            
            Focus on:
            - Momentum opportunities
            - Volatility trading potential  
            - News/event-driven moves
            - Technical breakout possibilities
            
            Keep analysis concise but aggressive (max 250 words).
            Remember: This is for HIGH-RISK investors who can handle major losses!
            """
            
            response = openai.ChatCompletion.create(
                engine=self.deployment,
                messages=[
                    {"role": "system", "content": "You are an expert in high-risk, aggressive stock trading for experienced investors who can handle significant losses. Be bold in your recommendations but honest about risks."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=600,
                temperature=0.4  # Slightly higher for more creative/aggressive analysis
            )
            
            return response.choices[0].message.content
        except Exception as e:
            return f"High-risk analysis: {stock_symbol} shows {metrics.get('volatility', 0):.1f}% volatility. High-risk investors should consider the extreme volatility for potential 20%+ moves in either direction."
    
    def calculate_high_risk_score(self, metrics: Dict[str, float]) -> int:
        """Calculate risk-reward score for aggressive investors"""
        score = 50  # Base score
        
        # Higher volatility = higher score for risk-takers
        volatility = metrics.get('volatility', 0)
        if volatility > 60:
            score += 25  # Very high volatility = opportunity
        elif volatility > 40:
            score += 15
        elif volatility > 25:
            score += 10
        else:
            score -= 10  # Too boring for high-risk investors
        
        # Beta scoring (higher beta = more sensitive to market)
        beta = metrics.get('beta', 1)
        if beta > 1.5:
            score += 15  # High beta = high risk/reward
        elif beta > 1.2:
            score += 10
        elif beta < 0.8:
            score -= 5  # Low beta = less exciting
        
        # Momentum scoring
        three_month_return = metrics.get('three_month_return', 0)
        if three_month_return > 30:
            score += 20  # Strong momentum
        elif three_month_return > 15:
            score += 15
        elif three_month_return < -30:
            score += 10  # Potential reversal opportunity
        elif three_month_return < -15:
            score += 5
        
        # Position in 52-week range
        position_52w = metrics.get('price_position_52w', 50)
        if position_52w > 80:
            score += 10  # Breaking out
        elif position_52w < 20:
            score += 15  # Potential reversal/bottom fishing
        
        # Max drawdown (paradoxically, higher drawdown can mean more upside potential)
        max_drawdown = abs(metrics.get('max_drawdown', 0))
        if max_drawdown > 40:
            score += 10  # Deep value/contrarian opportunity
        elif max_drawdown > 25:
            score += 5
        
        return max(0, min(100, score))
    
    def get_high_risk_recommendations(self, amount: int = 100000, categories: List[str] = None) -> List[Dict[str, Any]]:
        """Get recommendations specifically for high-risk investors"""
        if categories is None:
            categories = ['SMALLCAP', 'VOLATILE_LARGECAP', 'GROWTH_TECH', 'COMMODITY', 'HIGH_BETA_FINANCE']
        
        recommendations = []
        
        # Get stocks from selected categories
        all_stocks = []
        for category in categories:
            if category in self.high_risk_stocks:
                all_stocks.extend(self.high_risk_stocks[category])
        
        # Analyze each stock
        for symbol in all_stocks[:15]:  # Limit to 15 for performance
            try:
                # Get stock data
                ticker = yf.Ticker(symbol)
                data = ticker.history(period="1y")
                
                if data.empty:
                    continue
                
                # Calculate risk metrics
                metrics = self.calculate_risk_metrics(data)
                
                # Get AI analysis
                ai_analysis = self.get_high_risk_ai_analysis(symbol, metrics)
                
                # Calculate high-risk score
                risk_score = self.calculate_high_risk_score(metrics)
                
                # Determine aggressive recommendation
                if risk_score >= 85:
                    recommendation = "STRONG BUY - HIGH RISK"
                elif risk_score >= 70:
                    recommendation = "BUY - HIGH RISK"
                elif risk_score >= 55:
                    recommendation = "SPECULATIVE BUY"
                elif risk_score >= 40:
                    recommendation = "WATCH - HIGH VOLATILITY"
                else:
                    recommendation = "AVOID - LOW OPPORTUNITY"
                
                # Calculate aggressive target (higher multiples for risk-takers)
                current_price = metrics['current_price']
                if risk_score >= 80:
                    target_multiplier = 1.25  # 25% upside target
                elif risk_score >= 65:
                    target_multiplier = 1.20  # 20% upside target
                else:
                    target_multiplier = 1.15  # 15% upside target
                
                target_price = current_price * target_multiplier
                upside_percent = ((target_price - current_price) / current_price) * 100
                
                # Get company info
                try:
                    info = ticker.info
                    company_name = info.get('longName', symbol.replace('.NS', ''))
                    market_cap = info.get('marketCap', 0)
                except:
                    company_name = symbol.replace('.NS', '')
                    market_cap = 0
                
                # Calculate position size (higher allocation for higher conviction)
                if risk_score >= 80:
                    position_percent = 8  # 8% max for highest conviction
                elif risk_score >= 70:
                    position_percent = 6  # 6% for high conviction
                else:
                    position_percent = 4  # 4% for moderate
                
                position_size = (amount * position_percent) / 100
                
                # Calculate daily change percent
                if len(data) >= 2:
                    yesterday_price = data['Close'].iloc[-2]
                    change_percent = ((current_price - yesterday_price) / yesterday_price) * 100
                else:
                    change_percent = 0
                
                stock_rec = {
                    'symbol': symbol.replace('.NS', ''),
                    'company_name': company_name,
                    'current_price': current_price,
                    'target_price': target_price,
                    'upside_percent': upside_percent,
                    'change_percent': change_percent,  # Added this
                    'risk_score': risk_score,
                    'ai_score': risk_score,  # Added for compatibility
                    'recommendation': recommendation,
                    'analysis': ai_analysis,
                    'volatility': metrics.get('volatility', 0),
                    'beta': metrics.get('beta', 1),
                    'max_drawdown': metrics.get('max_drawdown', 0),
                    'three_month_return': metrics.get('three_month_return', 0),
                    'position_size_rs': position_size,
                    'position_percent': position_percent,
                    'market_cap': market_cap,
                    'risk_category': 'HIGH RISK - HIGH REWARD'
                }
                
                recommendations.append(stock_rec)
                
            except Exception as e:
                print(f"Error analyzing {symbol}: {e}")
                continue
        
        # Sort by risk score (highest first for aggressive investors)
        recommendations.sort(key=lambda x: x['risk_score'], reverse=True)
        
        return recommendations[:10]  # Return top 10 highest risk/reward opportunities
    
    def get_penny_stock_analysis(self) -> List[Dict[str, Any]]:
        """Special analysis for penny stocks - EXTREME RISK"""
        penny_recommendations = []
        
        for symbol in self.high_risk_stocks['PENNY_STOCKS']:
            try:
                ticker = yf.Ticker(symbol)
                data = ticker.history(period="6mo")
                
                if data.empty or data['Close'].iloc[-1] > 50:  # Skip if price > ₹50
                    continue
                
                current_price = data['Close'].iloc[-1]
                
                # Basic penny stock metrics
                avg_volume = data['Volume'].tail(10).mean()
                price_change_5d = ((current_price - data['Close'].iloc[-6]) / data['Close'].iloc[-6]) * 100 if len(data) >= 6 else 0
                
                # Extreme risk warning
                warning = "⚠️ EXTREME RISK: Penny stocks can lose 90%+ of value instantly!"
                
                penny_rec = {
                    'symbol': symbol.replace('.NS', ''),
                    'current_price': current_price,
                    'avg_volume': avg_volume,
                    'five_day_change': price_change_5d,
                    'risk_level': 'EXTREME',
                    'warning': warning,
                    'max_allocation': '1-2% max of total portfolio'
                }
                
                penny_recommendations.append(penny_rec)
                
            except Exception as e:
                continue
        
        return penny_recommendations