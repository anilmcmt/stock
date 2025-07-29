#!/usr/bin/env python3
"""
Startup script for Indian Stocks Expert FastAPI Application
"""

import sys
import os
import subprocess
import logging
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

def setup_environment():
    """Setup environment and dependencies"""
    print("🚀 Setting up Indian Stocks Expert FastAPI Application...")
    
    # Check Python version
    if sys.version_info < (3, 9):
        print("❌ Python 3.9 or higher is required")
        sys.exit(1)
    
    print(f"✅ Python {sys.version.split()[0]} detected")
    
    # Check if virtual environment exists
    venv_path = Path("venv")
    if not venv_path.exists():
        print("📦 Creating virtual environment...")
        subprocess.run([sys.executable, "-m", "venv", "venv"], check=True)
        
    # Determine activation script
    if os.name == 'nt':  # Windows
        activate_script = venv_path / "Scripts" / "activate.bat"
        pip_path = venv_path / "Scripts" / "pip"
    else:  # Unix/Linux/MacOS
        activate_script = venv_path / "bin" / "activate"
        pip_path = venv_path / "bin" / "pip"
    
    print("📚 Installing dependencies...")
    try:
        # Install dependencies
        subprocess.run([
            str(pip_path), "install", "-r", "requirements.txt"
        ], check=True)
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError:
        print("❌ Failed to install dependencies")
        sys.exit(1)

def create_directories():
    """Create necessary directories"""
    directories = ["logs", "data", "temp"]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"📁 Created directory: {directory}")

def check_environment_file():
    """Check and create environment file"""
    env_file = Path(".env")
    env_example = Path("env_example.txt")
    
    if not env_file.exists() and env_example.exists():
        print("⚙️ Creating .env file from example...")
        env_file.write_text(env_example.read_text())
        print("✅ .env file created. Please update it with your configuration.")
        print("🔑 Important: Update AZURE_OPENAI_API_KEY and other credentials!")
    elif not env_file.exists():
        print("⚠️  No .env file found. Please create one with your configuration.")

def run_database_migrations():
    """Run database migrations"""
    print("🗄️ Setting up database...")
    try:
        # Import here to avoid import errors during setup
        from app.database.database import init_db
        import asyncio
        
        asyncio.run(init_db())
        print("✅ Database initialized successfully")
    except Exception as e:
        print(f"⚠️  Database setup warning: {e}")
        print("📝 Database will be initialized on first API call")

def start_application():
    """Start the FastAPI application"""
    print("\n🎯 Starting Indian Stocks Expert API...")
    print("📊 Features available:")
    print("  • AI-powered stock analysis")
    print("  • Real-time market data")
    print("  • Technical analysis")
    print("  • Portfolio management")
    print("  • Auto trading integration")
    print("  • Market news analysis")
    print("  • Interactive AI chat")
    
    print("\n🌐 API will be available at:")
    print("  • Main API: http://localhost:8000")
    print("  • Documentation: http://localhost:8000/docs")
    print("  • Health Check: http://localhost:8000/api/v1/health")
    
    print("\n📋 API Endpoints:")
    print("  • GET  /api/v1/stocks/overview - Market overview")
    print("  • GET  /api/v1/stocks/{symbol} - Stock information")
    print("  • POST /api/v1/stocks/{symbol}/analyze - AI stock analysis")
    print("  • POST /api/v1/stocks/recommendations - Get recommendations")
    print("  • GET  /api/v1/technical/{symbol} - Technical analysis")
    print("  • GET  /api/v1/news/market - Market news")
    print("  • POST /api/v1/chat/message - AI chat")
    
    print("\n🚀 Starting server...")
    
    try:
        # Start with uvicorn
        os.system("uvicorn main:app --host 0.0.0.0 --port 8000 --reload")
    except KeyboardInterrupt:
        print("\n👋 Shutting down gracefully...")
    except Exception as e:
        print(f"❌ Failed to start server: {e}")
        sys.exit(1)

def main():
    """Main startup function"""
    try:
        setup_environment()
        create_directories()
        check_environment_file()
        run_database_migrations()
        start_application()
    except KeyboardInterrupt:
        print("\n👋 Setup cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Setup failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()