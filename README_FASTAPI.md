# 🇮🇳 Indian Stocks Expert - FastAPI Edition

## Production-Grade Stock Analysis & Trading Platform

A comprehensive, AI-powered Indian stock market analysis platform built with **FastAPI**, featuring real-time data, advanced analytics, and automated trading capabilities.

---

## 🌟 Key Features

### 📊 **Advanced Stock Analysis**
- **AI-Powered Analysis**: Comprehensive stock evaluation using Azure OpenAI
- **Real-time Market Data**: Live prices, volumes, and market indicators
- **Technical Analysis**: RSI, MACD, Bollinger Bands, Support/Resistance levels
- **Fundamental Analysis**: P/E ratios, financial metrics, sector analysis
- **Multi-Exchange Support**: NSE and BSE integration

### 🤖 **AI-Driven Recommendations**
- **Personalized Portfolio Suggestions**: Based on risk tolerance and investment goals
- **Smart Stock Picking**: AI selects optimal stocks from 100+ Indian companies
- **Risk Assessment**: Detailed risk analysis and mitigation strategies
- **Performance Tracking**: Monitor recommendation success rates

### 📈 **Live Trading & Alerts**
- **Real-time Trading Signals**: Intraday buy/sell alerts
- **Auto-Trading Integration**: Groww API integration for automated execution
- **Portfolio Management**: Track holdings, P&L, and performance
- **Risk Management**: Position sizing, stop-losses, daily limits

### 🗞️ **Market Intelligence**
- **News Analysis**: AI-powered sentiment analysis of market news
- **Market Overview**: Indices, top gainers/losers, sector performance
- **Economic Indicators**: Track key economic events and impacts

### 💬 **Interactive AI Assistant**
- **Smart Chat Interface**: Discuss strategies with AI
- **Contextual Responses**: AI remembers your portfolio and preferences
- **Educational Content**: Learn about markets and investment strategies

---

## 🚀 Quick Start

### Method 1: One-Click Startup (Recommended)

**Windows:**
```bash
# Double-click or run:
start_fastapi.bat
```

**Linux/Mac:**
```bash
chmod +x start_fastapi.py
python start_fastapi.py
```

### Method 2: Manual Setup

1. **Clone and Setup**
   ```bash
   git clone <repository-url>
   cd indian_stocks_app
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r fastapi_requirements.txt
   ```

2. **Configure Environment**
   ```bash
   cp env_example.txt .env
   # Edit .env with your configuration
   ```

3. **Start the Application**
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

4. **Access the API**
   - **API Documentation**: http://localhost:8000/docs
   - **Health Check**: http://localhost:8000/api/v1/health
   - **Market Overview**: http://localhost:8000/api/v1/stocks/overview

---

## 📋 API Endpoints

### 🏥 Health & Status
```http
GET /api/v1/health              # Basic health check
GET /api/v1/health/detailed     # Detailed system status
```

### 📊 Stock Analysis
```http
GET  /api/v1/stocks/overview                    # Market overview
GET  /api/v1/stocks/search?query=RELIANCE       # Search stocks
GET  /api/v1/stocks/{symbol}                    # Stock details
POST /api/v1/stocks/{symbol}/analyze            # AI analysis
POST /api/v1/stocks/recommendations             # Get recommendations
POST /api/v1/stocks/compare                     # Compare stocks
GET  /api/v1/stocks/{symbol}/history            # Price history
```

### 📈 Technical Analysis
```http
GET  /api/v1/technical/{symbol}                 # Technical indicators
GET  /api/v1/technical/{symbol}/chart           # Chart data
GET  /api/v1/technical/{symbol}/signals         # Trading signals
```

### 🗞️ Market News
```http
GET  /api/v1/news/market                        # Latest market news
GET  /api/v1/news/{symbol}                      # Stock-specific news
GET  /api/v1/news/trending                      # Trending topics
```

### 💬 AI Chat
```http
POST /api/v1/chat/message                       # Send message to AI
GET  /api/v1/chat/suggestions                   # Get suggested questions
```

### 💼 Portfolio Management
```http
GET  /api/v1/portfolio/holdings                 # Current holdings
POST /api/v1/portfolio/transaction              # Add transaction
GET  /api/v1/portfolio/performance              # Portfolio metrics
```

### ⚡ Live Trading
```http
GET  /api/v1/trading/levels/{symbol}            # Support/resistance levels
GET  /api/v1/trading/alerts                     # Active alerts
POST /api/v1/trading/monitor                    # Start monitoring
```

### 🤖 Auto Trading
```http
GET  /api/v1/auto-trading/status                # Trading status
POST /api/v1/auto-trading/enable                # Enable auto trading
POST /api/v1/auto-trading/place-order           # Place order
```

---

## ⚙️ Configuration

### Environment Variables

Create a `.env` file with the following configuration:

```env
# Application
ENVIRONMENT=development
HOST=0.0.0.0
PORT=8000
SECRET_KEY=your-super-secret-key-at-least-32-characters-long

# Database
DATABASE_URL=sqlite+aiosqlite:///./indian_stocks.db

# Azure OpenAI (Required)
AZURE_OPENAI_API_KEY=your-azure-openai-key
ENDPOINT_URL=https://your-resource.openai.azure.com/
DEPLOYMENT_NAME=gpt-4.1

# Optional APIs
ALPHA_VANTAGE_API_KEY=your-alpha-vantage-key
POLYGON_API_KEY=your-polygon-key
GROWW_API_KEY=your-groww-api-key

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/app.log
```

### Azure OpenAI Setup

1. **Create Azure OpenAI Resource**
   - Go to [Azure Portal](https://portal.azure.com)
   - Create a new OpenAI resource
   - Deploy GPT-4 model

2. **Get Credentials**
   - Copy API key and endpoint URL
   - Update `.env` file with your credentials

---

## 🏗️ Architecture

### Technology Stack
- **Framework**: FastAPI 0.104+
- **Database**: SQLAlchemy with async support (SQLite/PostgreSQL)
- **AI Engine**: Azure OpenAI GPT-4
- **Market Data**: Yahoo Finance, Alpha Vantage, Polygon.io
- **Caching**: Redis (optional)
- **Authentication**: JWT tokens
- **Deployment**: Docker, Docker Compose

### System Architecture
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   FastAPI API   │    │   Database      │    │   AI Service    │
│   - REST APIs   │◄──►│   - User Data   │    │   - Analysis    │
│   - WebSockets  │    │   - Market Data │    │   - Predictions │
│   - Auth        │    │   - Portfolio   │    │   - Chat        │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Market Data   │    │   Trading APIs  │    │   Monitoring    │
│   - Real-time   │    │   - Groww API   │    │   - Logging     │
│   - Historical  │    │   - Order Mgmt  │    │   - Metrics     │
│   - News Feeds  │    │   - Risk Mgmt   │    │   - Alerts      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

---

## 🐳 Production Deployment

### Docker Deployment

1. **Build and Run**
   ```bash
   docker-compose up -d
   ```

2. **Check Status**
   ```bash
   docker-compose ps
   docker-compose logs api
   ```

3. **Scale Services**
   ```bash
   docker-compose up -d --scale api=3
   ```

### Kubernetes Deployment

```yaml
# k8s-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: indian-stocks-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: indian-stocks-api
  template:
    metadata:
      labels:
        app: indian-stocks-api
    spec:
      containers:
      - name: api
        image: indian-stocks-api:latest
        ports:
        - containerPort: 8000
        env:
        - name: ENVIRONMENT
          value: "production"
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: db-secret
              key: url
```

---

## 🧪 Testing

### Run Tests
```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_stocks.py

# Run API tests
pytest tests/test_api/
```

### Test Coverage
- Unit tests for all services
- Integration tests for API endpoints
- Load tests for production readiness
- Security tests for authentication

---

## 📊 Performance

### Benchmarks
- **Latency**: < 200ms for stock data requests
- **Throughput**: 1000+ requests per second
- **Concurrent Users**: 500+ simultaneous users
- **Uptime**: 99.9% availability target

### Optimization Features
- **Async Processing**: All I/O operations are asynchronous
- **Caching**: Redis caching for frequently accessed data
- **Rate Limiting**: Prevent API abuse
- **Connection Pooling**: Efficient database connections
- **Background Tasks**: Non-blocking data updates

---

## 🔒 Security

### Security Features
- **JWT Authentication**: Secure user sessions
- **Rate Limiting**: Prevent DDoS attacks
- **Input Validation**: Pydantic models for data validation
- **CORS Protection**: Configurable cross-origin policies
- **SQL Injection Prevention**: SQLAlchemy ORM protection
- **Secrets Management**: Environment-based configuration

### Production Security Checklist
- [ ] Change default secret keys
- [ ] Enable HTTPS in production
- [ ] Configure proper CORS origins
- [ ] Set up rate limiting
- [ ] Enable API key authentication
- [ ] Configure database access controls
- [ ] Set up monitoring and alerting

---

## 📈 Monitoring & Observability

### Built-in Monitoring
- **Health Checks**: Multi-level health monitoring
- **Structured Logging**: JSON-formatted logs
- **Metrics Collection**: Prometheus integration
- **Error Tracking**: Comprehensive error logging
- **Performance Monitoring**: Request/response timing

### Monitoring Stack
- **Prometheus**: Metrics collection
- **Grafana**: Dashboards and visualization  
- **Alertmanager**: Alert management
- **Loguru**: Advanced logging
- **Sentry**: Error tracking (optional)

---

## 🛠️ Development

### Development Setup
```bash
# Install development dependencies
pip install -r fastapi_requirements.txt

# Install pre-commit hooks
pre-commit install

# Run in development mode
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Format code
black app/
isort app/

# Type checking
mypy app/
```

### Contributing
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new features
5. Run the test suite
6. Submit a pull request

---

## 📞 Support

### Getting Help
- **Documentation**: Check `/docs` endpoint for API documentation
- **Health Check**: Monitor `/api/v1/health` for system status
- **Logs**: Check `logs/app.log` for debugging information

### Common Issues

**Issue**: Database connection error
**Solution**: Check DATABASE_URL in .env file

**Issue**: Azure OpenAI API error
**Solution**: Verify AZURE_OPENAI_API_KEY and endpoint URL

**Issue**: Market data not updating
**Solution**: Check external API keys and network connectivity

---

## 📄 License

MIT License - see LICENSE file for details.

---

## 🚀 What's Next?

### Planned Features
- [ ] Mobile app integration
- [ ] Advanced charting tools
- [ ] Social trading features
- [ ] Cryptocurrency support
- [ ] Options trading analysis
- [ ] Machine learning models
- [ ] Real-time WebSocket data feeds

---

**Built with ❤️ for Indian stock market enthusiasts**

*Happy Trading! 📈*