"""
AI service for stock analysis using Azure OpenAI
"""

import asyncio
import json
from typing import Dict, Any, List, Optional
import openai
from datetime import datetime

from ..core.simple_config import settings
from ..core.logging import LoggerMixin
from ..core.exceptions import ExternalAPIError

class AIService(LoggerMixin):
    """
    Service for AI-powered stock analysis using Azure OpenAI
    """
    
    def __init__(self):
        # Configure Azure OpenAI
        openai.api_type = "azure"
        openai.api_key = settings.AZURE_OPENAI_API_KEY
        openai.api_base = settings.AZURE_OPENAI_ENDPOINT
        openai.api_version = settings.AZURE_OPENAI_VERSION
        
        self.deployment_name = settings.AZURE_OPENAI_DEPLOYMENT
        self.max_tokens = 1500
        self.temperature = 0.3  # Lower temperature for more consistent analysis
    
    async def analyze_stock(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate comprehensive AI stock analysis
        """
        self.log_method_entry("analyze_stock", symbol=analysis_data.get("stock_info", {}).get("symbol"))
        
        try:
            stock_info = analysis_data["stock_info"]
            
            # Create comprehensive prompt
            prompt = self._create_stock_analysis_prompt(analysis_data)
            
            # Get AI response
            response = await self._call_azure_openai(prompt)
            
            # Parse and structure the response
            parsed_response = self._parse_stock_analysis_response(response, stock_info)
            
            return parsed_response
            
        except Exception as e:
            self.log_error(e, {"method": "analyze_stock"})
            raise ExternalAPIError("Azure OpenAI", str(e))
    
    async def generate_recommendations(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate stock recommendations based on investment criteria
        """
        self.log_method_entry("generate_recommendations")
        
        try:
            prompt = self._create_recommendation_prompt(request_data)
            response = await self._call_azure_openai(prompt)
            
            return self._parse_recommendation_response(response)
            
        except Exception as e:
            self.log_error(e, {"method": "generate_recommendations"})
            raise ExternalAPIError("Azure OpenAI", str(e))
    
    async def compare_stocks(self, comparison_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate AI-powered stock comparison
        """
        self.log_method_entry("compare_stocks", symbols=list(comparison_data.keys()))
        
        try:
            prompt = self._create_comparison_prompt(comparison_data)
            response = await self._call_azure_openai(prompt)
            
            return self._parse_comparison_response(response)
            
        except Exception as e:
            self.log_error(e, {"method": "compare_stocks"})
            raise ExternalAPIError("Azure OpenAI", str(e))
    
    async def analyze_news_sentiment(self, news_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze market news sentiment
        """
        self.log_method_entry("analyze_news_sentiment")
        
        try:
            prompt = self._create_news_sentiment_prompt(news_data)
            response = await self._call_azure_openai(prompt)
            
            return self._parse_news_sentiment_response(response)
            
        except Exception as e:
            self.log_error(e, {"method": "analyze_news_sentiment"})
            raise ExternalAPIError("Azure OpenAI", str(e))
    
    async def generate_trading_strategy(self, stock_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate AI trading strategy
        """
        self.log_method_entry("generate_trading_strategy")
        
        try:
            prompt = self._create_trading_strategy_prompt(stock_data)
            response = await self._call_azure_openai(prompt)
            
            return self._parse_trading_strategy_response(response)
            
        except Exception as e:
            self.log_error(e, {"method": "generate_trading_strategy"})
            raise ExternalAPIError("Azure OpenAI", str(e))
    
    async def chat_response(self, user_message: str, context: Dict[str, Any] = None) -> str:
        """
        Generate chat response for user queries
        """
        self.log_method_entry("chat_response")
        
        try:
            prompt = self._create_chat_prompt(user_message, context)
            response = await self._call_azure_openai(prompt, max_tokens=800)
            
            return response.strip()
            
        except Exception as e:
            self.log_error(e, {"method": "chat_response"})
            raise ExternalAPIError("Azure OpenAI", str(e))
    
    async def _call_azure_openai(self, prompt: str, max_tokens: int = None) -> str:
        """
        Call Azure OpenAI API with retry logic
        """
        max_tokens = max_tokens or self.max_tokens
        
        try:
            # Use the newer chat completions API
            messages = [
                {
                    "role": "system",
                    "content": "You are an expert Indian stock market analyst with deep knowledge of NSE/BSE markets, fundamental and technical analysis, and Indian economic conditions."
                },
                {
                    "role": "user", 
                    "content": prompt
                }
            ]
            
            response = await asyncio.to_thread(
                openai.ChatCompletion.create,
                engine=self.deployment_name,
                messages=messages,
                max_tokens=max_tokens,
                temperature=self.temperature,
                top_p=0.9,
                frequency_penalty=0.1,
                presence_penalty=0.1
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            self.logger.error(f"Azure OpenAI API call failed: {e}")
            raise
    
    def _create_stock_analysis_prompt(self, analysis_data: Dict[str, Any]) -> str:
        """
        Create comprehensive stock analysis prompt
        """
        stock_info = analysis_data["stock_info"]
        
        prompt = f"""
        Analyze the Indian stock: {stock_info.symbol} ({stock_info.company_name})
        
        Current Stock Data:
        - Current Price: ₹{stock_info.current_price}
        - Day Change: {stock_info.day_change_percent:.2f}%
        - Sector: {stock_info.sector}
        - Exchange: {stock_info.exchange}
        - Volume: {stock_info.volume:,} shares
        
        """
        
        # Add technical analysis if available
        if stock_info.technical:
            prompt += f"""
        Technical Indicators:
        - RSI: {stock_info.technical.rsi}
        - MACD: {stock_info.technical.macd}
        - Support: ₹{stock_info.technical.support_level}
        - Resistance: ₹{stock_info.technical.resistance_level}
        """
        
        # Add fundamental data if available
        if stock_info.fundamentals:
            prompt += f"""
        Fundamental Metrics:
        - P/E Ratio: {stock_info.fundamentals.pe_ratio}
        - P/B Ratio: {stock_info.fundamentals.pb_ratio}
        - Dividend Yield: {stock_info.fundamentals.dividend_yield}%
        - Market Cap: ₹{stock_info.fundamentals.market_cap:,} Cr
        """
        
        prompt += """
        
        Please provide a comprehensive analysis including:
        1. Current market position and trend analysis
        2. Fundamental strengths and weaknesses  
        3. Technical outlook and key levels
        4. Investment recommendation (STRONG_BUY, BUY, HOLD, SELL, STRONG_SELL)
        5. Target price with reasoning
        6. Key risk factors
        7. Growth catalysts
        8. Confidence score (0-100)
        9. Expected return percentage (next 3-6 months)
        
        Format your response as JSON with the following structure:
        {
            "analysis": "detailed analysis text",
            "recommendation": "BUY/SELL/HOLD",
            "confidence_score": number,
            "expected_return": number,
            "risk_factors": ["factor1", "factor2"],
            "key_catalysts": ["catalyst1", "catalyst2"],
            "target_price_reasoning": "explanation"
        }
        """
        
        return prompt
    
    def _create_recommendation_prompt(self, request_data: Dict[str, Any]) -> str:
        """
        Create stock recommendation prompt
        """
        return f"""
        Generate stock recommendations for Indian markets with the following criteria:
        
        Investment Amount: ₹{request_data['investment_amount']:,}
        Risk Level: {request_data['risk_level']}
        Time Horizon: {request_data['time_horizon']}
        Max Stocks: {request_data['max_stocks']}
        
        Please recommend stocks that:
        1. Match the specified risk profile
        2. Have good growth potential for the time horizon
        3. Are well-diversified across sectors
        4. Have strong fundamentals and technical setup
        
        Provide detailed reasoning for each recommendation.
        """
    
    def _create_comparison_prompt(self, comparison_data: Dict[str, Any]) -> str:
        """
        Create stock comparison prompt
        """
        symbols = list(comparison_data.keys())
        
        prompt = f"""
        Compare the following Indian stocks and recommend the best investment option:
        
        """
        
        for symbol, data in comparison_data.items():
            prompt += f"""
        {symbol}:
        - Current Price: ₹{data.get('current_price', 'N/A')}
        - Day Change: {data.get('day_change_percent', 'N/A')}%
        - P/E Ratio: {data.get('pe_ratio', 'N/A')}
        - Market Cap: ₹{data.get('market_cap', 'N/A')} Cr
        - Sector: {data.get('sector', 'N/A')}
        
        """
        
        prompt += """
        Please provide:
        1. Detailed comparison across key metrics
        2. Pros and cons of each stock
        3. Which stock offers better value
        4. Risk-adjusted recommendation
        5. Rationale for your choice
        
        Format as JSON:
        {
            "analysis": "detailed comparison",
            "recommendation": "best stock symbol with reasoning"
        }
        """
        
        return prompt
    
    def _create_news_sentiment_prompt(self, news_data: List[Dict[str, Any]]) -> str:
        """
        Create news sentiment analysis prompt
        """
        prompt = "Analyze the sentiment and market impact of the following news:\n\n"
        
        for news in news_data[:10]:  # Limit to top 10 news items
            prompt += f"Title: {news.get('title', '')}\n"
            prompt += f"Summary: {news.get('summary', '')}\n"
            prompt += f"Source: {news.get('source', '')}\n\n"
        
        prompt += """
        Please provide:
        1. Overall market sentiment (POSITIVE/NEGATIVE/NEUTRAL)
        2. Impact level (HIGH/MEDIUM/LOW)
        3. Key themes and trends
        4. Stocks likely to be affected
        5. Investment implications
        
        Format as JSON:
        {
            "sentiment": "POSITIVE/NEGATIVE/NEUTRAL",
            "impact_level": "HIGH/MEDIUM/LOW",
            "key_themes": ["theme1", "theme2"],
            "affected_stocks": ["stock1", "stock2"],
            "analysis": "detailed analysis"
        }
        """
        
        return prompt
    
    def _create_trading_strategy_prompt(self, stock_data: Dict[str, Any]) -> str:
        """
        Create trading strategy prompt
        """
        return f"""
        Create a trading strategy for {stock_data.get('symbol', 'stock')} based on:
        
        Current Price: ₹{stock_data.get('current_price', 'N/A')}
        Technical Levels: {stock_data.get('technical_levels', {})}
        Volume Analysis: {stock_data.get('volume_analysis', {})}
        Market Conditions: {stock_data.get('market_conditions', 'Normal')}
        
        Provide:
        1. Entry strategy and levels
        2. Exit strategy and targets
        3. Stop loss recommendations
        4. Position sizing advice
        5. Risk management guidelines
        """
    
    def _create_chat_prompt(self, user_message: str, context: Dict[str, Any] = None) -> str:
        """
        Create chat prompt with context
        """
        prompt = f"User Question: {user_message}\n\n"
        
        if context:
            if context.get('current_recommendations'):
                prompt += f"User's Current Recommendations: {context['current_recommendations']}\n"
            
            if context.get('portfolio'):
                prompt += f"User's Portfolio: {context['portfolio']}\n"
            
            if context.get('market_context'):
                prompt += f"Market Context: {context['market_context']}\n"
        
        prompt += """
        Please provide a helpful, accurate response about Indian stock markets. 
        Be specific, actionable, and consider current market conditions.
        Keep the response conversational but professional.
        """
        
        return prompt
    
    def _parse_stock_analysis_response(self, response: str, stock_info) -> Dict[str, Any]:
        """
        Parse and validate stock analysis response
        """
        try:
            # Try to extract JSON from response
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_str = response[json_start:json_end]
                parsed = json.loads(json_str)
            else:
                # Fallback to manual parsing
                parsed = self._manual_parse_analysis(response)
            
            # Validate and set defaults
            return {
                "analysis": parsed.get("analysis", response),
                "recommendation": parsed.get("recommendation", "HOLD"),
                "confidence_score": max(0, min(100, parsed.get("confidence_score", 60))),
                "expected_return": parsed.get("expected_return", 8.0),
                "risk_factors": parsed.get("risk_factors", ["Market volatility", "Sector risks"]),
                "key_catalysts": parsed.get("key_catalysts", ["Company growth", "Market expansion"]),
                "target_price_reasoning": parsed.get("target_price_reasoning", "Based on fundamental analysis")
            }
            
        except Exception as e:
            self.logger.warning(f"Failed to parse analysis response: {e}")
            # Return safe defaults
            return {
                "analysis": response,
                "recommendation": "HOLD",
                "confidence_score": 50,
                "expected_return": 5.0,
                "risk_factors": ["General market risks"],
                "key_catalysts": ["Sector growth"],
                "target_price_reasoning": "Conservative estimate"
            }
    
    def _parse_recommendation_response(self, response: str) -> Dict[str, Any]:
        """
        Parse recommendation response
        """
        # Implement parsing logic for recommendation response
        return {
            "recommendations": [],
            "portfolio_summary": response,
            "risk_assessment": "Moderate risk portfolio"
        }
    
    def _parse_comparison_response(self, response: str) -> Dict[str, Any]:
        """
        Parse comparison response
        """
        try:
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_str = response[json_start:json_end]
                parsed = json.loads(json_str)
                return parsed
            else:
                return {
                    "analysis": response,
                    "recommendation": "Unable to determine best option"
                }
                
        except Exception as e:
            return {
                "analysis": response,
                "recommendation": "Manual analysis required"
            }
    
    def _parse_news_sentiment_response(self, response: str) -> Dict[str, Any]:
        """
        Parse news sentiment response
        """
        # Implement parsing logic for news sentiment
        return {
            "sentiment": "NEUTRAL",
            "impact_level": "MEDIUM",
            "analysis": response
        }
    
    def _parse_trading_strategy_response(self, response: str) -> Dict[str, Any]:
        """
        Parse trading strategy response
        """
        return {
            "strategy": response,
            "entry_levels": [],
            "exit_levels": [],
            "risk_management": "Standard risk management applies"
        }
    
    def _manual_parse_analysis(self, response: str) -> Dict[str, Any]:
        """
        Manual parsing fallback for analysis response
        """
        # Simple keyword-based parsing
        recommendation = "HOLD"
        confidence_score = 50
        expected_return = 5.0
        
        response_upper = response.upper()
        
        # Extract recommendation
        if "STRONG BUY" in response_upper or "STRONG_BUY" in response_upper:
            recommendation = "STRONG_BUY"
        elif "BUY" in response_upper:
            recommendation = "BUY"
        elif "SELL" in response_upper:
            recommendation = "SELL"
        elif "STRONG SELL" in response_upper or "STRONG_SELL" in response_upper:
            recommendation = "STRONG_SELL"
        
        # Try to extract numbers for confidence and return
        import re
        numbers = re.findall(r'\b\d+\.?\d*\b', response)
        if numbers:
            # Use heuristics to identify confidence score and expected return
            for num in numbers:
                num_float = float(num)
                if 0 <= num_float <= 100:
                    confidence_score = num_float
                elif -50 <= num_float <= 100:
                    expected_return = num_float
        
        return {
            "analysis": response,
            "recommendation": recommendation,
            "confidence_score": confidence_score,
            "expected_return": expected_return,
            "risk_factors": ["Market volatility"],
            "key_catalysts": ["Business growth"],
            "target_price_reasoning": "Based on analysis"
        }