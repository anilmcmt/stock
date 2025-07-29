"""Debug configuration issues"""

import os
import sys
from pathlib import Path

print("Python version:", sys.version)
print("Current directory:", os.getcwd())
print("Script directory:", Path(__file__).parent)

# Check if .env file exists
env_file = Path(".env")
print(f"\n.env file exists: {env_file.exists()}")
if env_file.exists():
    print(f".env file path: {env_file.absolute()}")

# Try to load dotenv
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("✅ dotenv loaded successfully")
except Exception as e:
    print(f"❌ Error loading dotenv: {e}")

# Check environment variables
print("\nEnvironment variables:")
print(f"AZURE_OPENAI_API_KEY: {'SET' if os.getenv('AZURE_OPENAI_API_KEY') else 'NOT SET'}")
print(f"ENDPOINT_URL: {'SET' if os.getenv('ENDPOINT_URL') else 'NOT SET'}")
print(f"DATABASE_URL: {'SET' if os.getenv('DATABASE_URL') else 'NOT SET'}")

# Test Pydantic imports
print("\nTesting Pydantic imports:")
try:
    from pydantic import BaseModel, Field
    print("✅ pydantic imported successfully")
except Exception as e:
    print(f"❌ Error importing pydantic: {e}")

try:
    from pydantic_settings import BaseSettings
    print("✅ pydantic_settings imported successfully")
except Exception as e:
    print(f"❌ Error importing pydantic_settings: {e}")

# Test minimal settings class
print("\nTesting minimal settings class:")
try:
    from pydantic_settings import BaseSettings
    
    class MinimalSettings(BaseSettings):
        test_value: str = "default"
        
        class Config:
            env_file = ".env"
    
    settings = MinimalSettings()
    print("✅ Minimal settings created successfully")
    print(f"   test_value: {settings.test_value}")
except Exception as e:
    print(f"❌ Error creating minimal settings: {e}")
    import traceback
    traceback.print_exc()