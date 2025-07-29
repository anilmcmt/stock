#!/usr/bin/env python3
"""Test if environment variables are loading correctly"""

import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

print("Testing environment variables...")
print("-" * 50)

# Check key environment variables
env_vars = {
    "AZURE_OPENAI_API_KEY": os.getenv("AZURE_OPENAI_API_KEY", "NOT SET"),
    "ENDPOINT_URL": os.getenv("ENDPOINT_URL", "NOT SET"),
    "DEPLOYMENT_NAME": os.getenv("DEPLOYMENT_NAME", "NOT SET"),
    "DATABASE_URL": os.getenv("DATABASE_URL", "NOT SET"),
    "SECRET_KEY": os.getenv("SECRET_KEY", "NOT SET"),
}

for key, value in env_vars.items():
    if value == "NOT SET":
        print(f"❌ {key}: {value}")
    else:
        # Show only first 20 chars for security
        display_value = value[:20] + "..." if len(value) > 20 else value
        print(f"✅ {key}: {display_value}")

print("-" * 50)

# Test loading settings
try:
    from app.core.config import settings
    print("✅ Settings loaded successfully!")
    print(f"   - Environment: {settings.ENVIRONMENT}")
    print(f"   - Host: {settings.HOST}")
    print(f"   - Port: {settings.PORT}")
except Exception as e:
    print(f"❌ Error loading settings: {e}")