import openai
import os
import json
import yfinance as yf
from datetime import datetime
from typing import List, Dict, Any, Optional
from .recommendation_memory import RecommendationMemory

class AIStockChatbot:
    def __init__(self):
        openai.api_type = "azure"
        openai.api_base = os.getenv("ENDPOINT_URL", "https://vfin.openai.azure.com/")
        openai.api_version = "2025-01-01-preview"
        openai.api_key = os.getenv("AZURE_OPENAI_API_KEY")
        self.deployment = os.getenv("DEPLOYMENT_NAME", "gpt-4.1")
        
        self.memory = RecommendationMemory()
        
        # Chat context and personality
        self.system_prompt = """You are an expert Indian stock market AI advisor with deep knowledge of NSE/BSE stocks. 
        You have access to real-time data and user's recommendation history. You are helpful, professional, 
        and provide actionable insights. You can:

        1. Discuss specific stock recommendations in detail
        2. Answer questions about technical analysis
        3. Explain market trends and news impact
        4. Provide risk management advice
        5. Help with portfolio allocation
        6. Clarify recommendation reasoning
        7. Suggest entry/exit strategies
        8. Compare different stock options

        Guidelines:
        - Always mention risks appropriately
        - Use ₹ for Indian rupee prices
        - Reference current market conditions
        - Be conversational but professional
        - Provide specific, actionable advice
        - Ask clarifying questions when needed
        - Remember user's risk tolerance from context

        If user asks about a specific stock, get real-time data and provide current analysis.
        If discussing recommendations, reference the user's actual recommendation history when relevant.
        """
        
        # Initialize conversation history
        self.conversation_history = []
    
    def get_current_stock_data(self, symbol: str) -> Dict[str, Any]:
        """Get real-time stock data for chat context"""
        try:
            # Add .NS suffix if not present
            if not symbol.endswith('.NS') and not symbol.endswith('.BO'):
                symbol = f"{symbol}.NS"
            
            ticker = yf.Ticker(symbol)
            data = ticker.history(period="5d")
            info = ticker.info
            
            if data.empty:
                return {'error': f'No data found for {symbol}'}
            
            current_price = data['Close'].iloc[-1]
            prev_price = data['Close'].iloc[-2] if len(data) >= 2 else current_price
            change_percent = ((current_price - prev_price) / prev_price) * 100
            
            return {
                'symbol': symbol,
                'current_price': current_price,
                'change_percent': change_percent,
                'volume': data['Volume'].iloc[-1],
                'high_52w': info.get('fiftyTwoWeekHigh', 'N/A'),
                'low_52w': info.get('fiftyTwoWeekLow', 'N/A'),
                'market_cap': info.get('marketCap', 'N/A'),
                'pe_ratio': info.get('trailingPE', 'N/A'),
                'company_name': info.get('longName', symbol.replace('.NS', ''))
            }
        except Exception as e:
            return {'error': f'Error fetching data for {symbol}: {str(e)}'}
    
    def get_user_context(self) -> str:
        """Get user's recommendation context for better responses"""
        try:
            # Get recent recommendations
            recent_recs = self.memory.get_all_recommendations(limit=5)
            active_recs = self.memory.get_active_recommendations()
            stats = self.memory.get_performance_stats()
            
            context = f"""
            User's Current Context:
            - Active Recommendations: {len(active_recs)}
            - Total Recommendations Made: {stats['total_recommendations']}
            - Success Rate: {stats['success_rate']:.1f}%
            - Average Return: {stats['average_return']:.2f}%
            
            Recent Recommendations:
            """
            
            for rec in recent_recs[:3]:
                status = rec.get('status', 'ACTIVE')
                profit_loss = rec.get('profit_loss_percent', 'N/A')
                context += f"- {rec['stock_symbol']}: {rec['recommendation_type']} at ₹{rec['entry_price']:.2f} ({status}) P&L: {profit_loss}%\n"
            
            return context
            
        except Exception as e:
            return "No recommendation history available."
    
    def generate_response(self, user_message: str, include_stock_data: Optional[str] = None) -> str:
        """Generate AI response to user message"""
        try:
            # Get user context
            user_context = self.get_user_context()
            
            # Get stock data if requested
            stock_context = ""
            if include_stock_data:
                stock_data = self.get_current_stock_data(include_stock_data)
                if 'error' not in stock_data:
                    stock_context = f"""
                    Current Stock Data for {stock_data['symbol']}:
                    - Company: {stock_data['company_name']}
                    - Current Price: ₹{stock_data['current_price']:.2f}
                    - Today's Change: {stock_data['change_percent']:.2f}%
                    - Volume: {stock_data['volume']:,}
                    - 52W High: ₹{stock_data['high_52w']}
                    - 52W Low: ₹{stock_data['low_52w']}
                    - Market Cap: {stock_data['market_cap']}
                    - P/E Ratio: {stock_data['pe_ratio']}
                    """
            
            # Prepare messages for API
            messages = [
                {"role": "system", "content": self.system_prompt},
                {"role": "system", "content": f"User Context: {user_context}"},
            ]
            
            if stock_context:
                messages.append({"role": "system", "content": f"Stock Data: {stock_context}"})
            
            # Add conversation history
            for msg in self.conversation_history[-6:]:  # Keep last 6 messages for context
                messages.append(msg)
            
            # Add current user message
            messages.append({"role": "user", "content": user_message})
            
            # Generate response
            response = openai.ChatCompletion.create(
                engine=self.deployment,
                messages=messages,
                max_tokens=800,
                temperature=0.7,
                presence_penalty=0.1,
                frequency_penalty=0.1
            )
            
            ai_response = response.choices[0].message.content
            
            # Update conversation history
            self.conversation_history.append({"role": "user", "content": user_message})
            self.conversation_history.append({"role": "assistant", "content": ai_response})
            
            # Keep conversation history manageable
            if len(self.conversation_history) > 20:
                self.conversation_history = self.conversation_history[-20:]
            
            return ai_response
            
        except Exception as e:
            return f"I apologize, but I'm having trouble processing your request right now. Error: {str(e)[:100]}..."
    
    def clear_conversation(self):
        """Clear conversation history"""
        self.conversation_history = []
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """Get formatted conversation history"""
        return self.conversation_history
    
    def suggest_questions(self, recommendation_data: Optional[List[Dict]] = None) -> List[str]:
        """Suggest relevant questions based on recommendations"""
        if recommendation_data and len(recommendation_data) > 0:
            # Personalized suggestions based on actual recommendations
            top_stock = recommendation_data[0]['symbol']
            suggestions = [
                f"Why did you recommend {top_stock}? What's your analysis?",
                f"What's the risk in {top_stock}? Should I be worried?",
                f"When should I sell {top_stock}? What's the exit strategy?",
                "How should I allocate my portfolio among these recommendations?",
                "Which of these stocks has the highest upside potential?",
                "Are there any upcoming events that could affect these stocks?",
                "How do these recommendations fit with current market conditions?"
            ]
        else:
            # General suggestions
            suggestions = [
                "What do you think about the current Indian market conditions?",
                "Which sectors look promising for the next few months?",
                "How should a beginner start investing in Indian stocks?",
                "What are the key technical indicators I should watch?",
                "Can you explain the difference between NSE and BSE?",
                "What's your view on the current NIFTY 50 levels?",
                "How does global market volatility affect Indian stocks?"
            ]
        
        return suggestions[:5]  # Return top 5 suggestions

class ChatInterface:
    """Enhanced chat interface for Streamlit"""
    
    def __init__(self):
        self.chatbot = AIStockChatbot()
    
    def extract_stock_symbol(self, message: str) -> Optional[str]:
        """Extract stock symbol from user message"""
        # Common Indian stock symbols
        symbols = [
            'RELIANCE', 'TCS', 'HDFCBANK', 'ICICIBANK', 'INFY', 'HINDUNILVR', 
            'ITC', 'SBIN', 'BHARTIARTL', 'KOTAKBANK', 'LT', 'ASIANPAINT',
            'AXISBANK', 'MARUTI', 'SUNPHARMA', 'ULTRACEMCO', 'TITAN', 'NESTLEIND',
            'WIPRO', 'TECHM', 'HCLTECH', 'ADANIPORTS', 'TATASTEEL', 'JSWSTEEL',
            'ZOMATO', 'PAYTM', 'NAUKRI'
        ]
        
        message_upper = message.upper()
        for symbol in symbols:
            if symbol in message_upper:
                return symbol
        
        return None
    
    def process_message(self, user_message: str) -> str:
        """Process user message and return AI response"""
        # Check if user is asking about a specific stock
        stock_symbol = self.extract_stock_symbol(user_message)
        
        # Generate response with stock data if relevant
        response = self.chatbot.generate_response(user_message, stock_symbol)
        
        return response
    
    def get_quick_actions(self) -> List[Dict[str, str]]:
        """Get quick action buttons for the chat"""
        return [
            {"text": "📊 Analyze Current Market", "action": "analyze_market"},
            {"text": "📈 Check My Portfolio", "action": "check_portfolio"}, 
            {"text": "🎯 Update My Recommendations", "action": "update_recommendations"},
            {"text": "⚠️ Risk Assessment", "action": "risk_assessment"},
            {"text": "📰 Latest Market News", "action": "latest_news"},
            {"text": "🔄 Clear Chat", "action": "clear_chat"}
        ]
    
    def handle_quick_action(self, action: str) -> str:
        """Handle quick action buttons"""
        action_prompts = {
            "analyze_market": "Can you analyze the current Indian stock market conditions and give me your outlook?",
            "check_portfolio": "How is my portfolio performing based on your recommendations?",
            "update_recommendations": "Should I make any changes to my current stock positions?",
            "risk_assessment": "Please assess the risk level of my current investments.",
            "latest_news": "What are the key market news and events I should know about today?",
            "clear_chat": ""
        }
        
        if action == "clear_chat":
            self.chatbot.clear_conversation()
            return "Chat cleared! How can I help you with your investments today?"
        
        prompt = action_prompts.get(action, "")
        if prompt:
            return self.process_message(prompt)
        
        return "I'm not sure how to handle that action. Please try asking me a specific question!"