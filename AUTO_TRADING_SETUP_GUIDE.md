# 🤖 AUTO-TRADING SETUP GUIDE

## ⚠️ CRITICAL: READ DISCLAIMER FIRST
**Before proceeding, you MUST read and understand `TRADING_RESPONSIBILITY_DISCLAIMER.md`**

## 🚀 Quick Setup for Auto-Trading

### Step 1: Configure Auto-Startup
```bash
# Run the setup script
python setup_autostart.py
```
Choose option 1 to add to Windows startup.

### Step 2: Start Background Trading Service
```bash
# For immediate start
python background_trader.py
```

### Step 3: Enable Web Interface (Optional)
```bash
# Start the Streamlit app
streamlit run app.py
```

## 🛠️ What Gets Set Up

### ✅ Auto-Startup Features
- **Windows Startup**: App starts when computer boots
- **Desktop Shortcut**: Easy manual start option
- **Background Service**: Continuous market monitoring
- **Automatic Trading**: Execute AI recommendations

### 🔄 Trading Schedule
- **Market Hours**: 9:15 AM - 3:30 PM (Monday-Friday)
- **Analysis Frequency**: Every 5 minutes during market hours
- **Daily Reset**: Counters reset at midnight
- **Weekend**: No trading (market closed)

### 🛡️ Safety Controls
- **Daily Loss Limit**: Max ₹5,000 loss per day
- **Position Limit**: Max ₹50,000 per position  
- **Trade Frequency**: Max 2 trades per stock per day
- **Confidence Filter**: Only >70% confidence trades
- **Market Hours Only**: No after-hours trading

## 📊 How It Works

### 1. Market Analysis (Every 5 Minutes)
```
AI analyzes → High confidence signal → Risk check → Execute trade
```

### 2. Monitored Stocks
- RELIANCE, TCS, INFY, HDFCBANK, ICICIBANK
- BHARTIARTL, SBIN, LT, ASIANPAINT, MARUTI  
- KPITTECH, WIPRO, TECHM

### 3. Trade Execution Flow
1. **AI Analysis**: GPT-4.1 analyzes stock data
2. **Confidence Check**: Only >70% confidence trades
3. **Risk Management**: Position sizing and limits
4. **Order Placement**: Execute through Grow API
5. **Logging**: Record all trades and outcomes

## 📁 Important Files

### Core Files
- `background_trader.py` - Main trading service
- `auto_start.bat` - Windows startup script  
- `app.py` - Web interface (optional)
- `.env` - Your Grow API credentials

### Logs & Data
- `data/trading_log.txt` - All trading activity
- `data/recommendations.db` - AI recommendations history
- `data/live_alerts.db` - Real-time trading alerts

## 🎛️ Controls & Monitoring

### Start/Stop Trading
```bash
# Start background trading
python background_trader.py

# Stop trading
Ctrl+C (in the terminal)
```

### Web Interface
```bash
# Start web app
streamlit run app.py

# Access at: http://localhost:8501
```

### Check Status
- View `data/trading_log.txt` for detailed logs
- Use web interface for real-time status
- Check Grow app for actual positions

## ⚠️ IMPORTANT REMINDERS

### 🔴 Your Responsibilities
- **Monitor daily**: Check system status and performance
- **Maintain funds**: Ensure adequate account balance
- **Stay informed**: Understand what the system is doing
- **Be ready to intervene**: Stop trading if needed

### 🔴 Safety Checklist
- [ ] Read and understood the disclaimer
- [ ] Tested in simulation mode first
- [ ] Have sufficient funds (recommended ₹50,000+)
- [ ] Know how to stop the system
- [ ] Plan to check daily

### 🔴 Emergency Stop
1. Close the `background_trader.py` terminal
2. Disable auto-trading in web interface
3. Manually manage positions in Grow app

## 📈 Performance Monitoring

The system automatically tracks:
- **Daily P&L**: Profit/loss calculations
- **Win Rate**: Percentage of profitable trades
- **Risk Metrics**: Actual vs target risk levels
- **Execution Quality**: Order fill rates and slippage

## 🚨 When to Intervene

**Stop the system if:**
- Daily losses exceed your comfort level
- System behaves unexpectedly
- Market conditions change dramatically
- Technical issues occur
- You need manual control

## 📞 Support & Resources

- **System Logs**: Check `data/trading_log.txt`
- **Grow Support**: Through your Grow app
- **Market Data**: NSE/BSE official websites
- **Regulatory Info**: SEBI website

---

## ✅ FINAL CHECKLIST

Before going live:
- [ ] Disclaimer read and understood
- [ ] System tested in simulation mode
- [ ] Grow API credentials verified
- [ ] Auto-startup configured (if desired)
- [ ] Emergency stop procedures understood
- [ ] Adequate funds available
- [ ] Monitoring plan in place

**Remember: YOU are in control and responsible for all trading decisions and outcomes.**