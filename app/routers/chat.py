"""
AI Chat Router
"""

from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any, List, Optional
from datetime import datetime
from pydantic import BaseModel
import logging
import uuid

logger = logging.getLogger(__name__)

router = APIRouter()

class ChatMessage(BaseModel):
    message: str
    conversation_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    conversation_id: str
    data: Optional[Dict[str, Any]] = None

# In-memory storage for conversations (replace with database in production)
conversations = {}

@router.post("/message")
async def send_message(chat_message: ChatMessage):
    """Send message to AI assistant"""
    try:
        # Generate or use existing conversation ID
        conversation_id = chat_message.conversation_id or str(uuid.uuid4())
        
        # Store message in conversation
        if conversation_id not in conversations:
            conversations[conversation_id] = []
        
        conversations[conversation_id].append({
            "sender": "user",
            "content": chat_message.message,
            "timestamp": datetime.utcnow()
        })
        
        # Generate AI response based on message content
        response = generate_ai_response(chat_message.message)
        
        # Store AI response
        conversations[conversation_id].append({
            "sender": "ai",
            "content": response["response"],
            "timestamp": datetime.utcnow(),
            "data": response.get("data")
        })
        
        return ChatResponse(
            response=response["response"],
            conversation_id=conversation_id,
            data=response.get("data")
        )
    except Exception as e:
        logger.error(f"Error in chat: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history")
async def get_chat_history():
    """Get chat history"""
    try:
        history = []
        for conv_id, messages in conversations.items():
            if messages:
                history.append({
                    "id": conv_id,
                    "timestamp": messages[0]["timestamp"].isoformat(),
                    "first_message": messages[0]["content"][:100] + "..." if len(messages[0]["content"]) > 100 else messages[0]["content"],
                    "message_count": len(messages)
                })
        
        return {
            "conversations": sorted(history, key=lambda x: x["timestamp"], reverse=True)[:10]
        }
    except Exception as e:
        logger.error(f"Error getting history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/conversation/{conversation_id}")
async def get_conversation(conversation_id: str):
    """Get specific conversation"""
    try:
        if conversation_id not in conversations:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        messages = []
        for msg in conversations[conversation_id]:
            messages.append({
                "sender": msg["sender"],
                "content": msg["content"],
                "timestamp": msg["timestamp"].isoformat(),
                "data": msg.get("data")
            })
        
        return {"messages": messages}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting conversation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

def generate_ai_response(message: str) -> Dict[str, Any]:
    """Generate AI response based on message content"""
    message_lower = message.lower()
    
    # Stock analysis queries
    if any(word in message_lower for word in ["analyze", "analysis", "tell me about"]):
        if "tcs" in message_lower:
            return {
                "response": "TCS (Tata Consultancy Services) is currently trading at ₹3,650.50, up 3.25% today. The stock has shown strong momentum with good volume support. Technical indicators suggest a bullish trend with RSI at 65. The company recently reported strong quarterly earnings beating estimates. Would you like me to provide more detailed analysis?",
                "data": {
                    "stocks": [{"symbol": "TCS", "price": 3650.50, "change": 3.25}]
                }
            }
        elif "infosys" in message_lower or "infy" in message_lower:
            return {
                "response": "Infosys (INFY) is trading at ₹1,425.30, up 2.85% today. The stock is showing positive momentum supported by strong IT sector performance. Recent contract wins and digital transformation deals are driving growth. The stock is trading above its 50-day moving average, indicating strength.",
                "data": {
                    "stocks": [{"symbol": "INFY", "price": 1425.30, "change": 2.85}]
                }
            }
    
    # Market queries
    elif any(word in message_lower for word in ["market", "nifty", "sensex"]):
        return {
            "response": "The Indian markets are showing positive momentum today. NIFTY 50 is up 0.64% at 19,750.25 points, while SENSEX gained 0.63% to close at 65,982.45. The rally is led by IT and banking stocks. Market sentiment remains bullish with good participation from FIIs.",
            "data": {
                "indices": {
                    "NIFTY50": {"value": 19750.25, "change": 0.64},
                    "SENSEX": {"value": 65982.45, "change": 0.63}
                }
            }
        }
    
    # Recommendation queries
    elif any(word in message_lower for word in ["recommend", "buy", "sell", "should i"]):
        return {
            "response": "Based on current market conditions, here are my top recommendations:\n\n1. **TCS** - Strong buy with target ₹3,800\n2. **HDFC Bank** - Buy on dips, target ₹1,750\n3. **Reliance** - Hold with stop loss at ₹2,400\n\nThese recommendations are based on technical and fundamental analysis. Always do your own research and consider your risk tolerance.",
            "data": {
                "actions": [
                    {"label": "View Detailed Analysis", "onclick": "viewRecommendations()"}
                ]
            }
        }
    
    # Portfolio queries
    elif any(word in message_lower for word in ["portfolio", "holdings", "investments"]):
        return {
            "response": "To analyze your portfolio, I'll need to access your holdings. Based on general market conditions, ensure you have:\n\n1. Diversification across sectors\n2. Mix of large, mid, and small-cap stocks\n3. Regular profit booking in overvalued stocks\n4. Stop losses to protect capital\n\nWould you like me to analyze specific stocks in your portfolio?",
            "data": {
                "actions": [
                    {"label": "View Portfolio", "onclick": "viewPortfolio()"}
                ]
            }
        }
    
    # Technical analysis queries
    elif any(word in message_lower for word in ["technical", "chart", "pattern", "indicator"]):
        return {
            "response": "For technical analysis, I look at multiple indicators:\n\n1. **Moving Averages**: Check if price is above 50 & 200 DMA\n2. **RSI**: Look for oversold (<30) or overbought (>70) levels\n3. **MACD**: Watch for crossovers and divergences\n4. **Volume**: Confirm price moves with volume\n5. **Chart Patterns**: Identify support/resistance levels\n\nWhich stock would you like me to analyze technically?",
            "data": {
                "actions": [
                    {"label": "Open Technical Charts", "onclick": "window.location.href='/technical'"}
                ]
            }
        }
    
    # News queries
    elif any(word in message_lower for word in ["news", "latest", "update"]):
        return {
            "response": "Here are the latest market updates:\n\n1. **IT stocks rally** on strong Q3 earnings\n2. **Banking sector** shows resilience despite rate concerns\n3. **Auto stocks** under pressure due to chip shortage\n4. **Pharma sector** gains on export growth\n\nMarket sentiment remains cautiously optimistic with focus on earnings season.",
            "data": {
                "actions": [
                    {"label": "Read Full News", "onclick": "window.location.href='/news'"}
                ]
            }
        }
    
    # Default response
    else:
        return {
            "response": "I'm here to help you with stock market analysis, recommendations, and insights. You can ask me about:\n\n• Specific stock analysis (e.g., 'Analyze TCS')\n• Market overview and trends\n• Investment recommendations\n• Portfolio advice\n• Technical analysis\n• Latest market news\n\nWhat would you like to know?",
            "data": None
        }