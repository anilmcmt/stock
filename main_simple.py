"""
Simple FastAPI app for testing
"""

from fastapi import FastAPI
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Create simple FastAPI app
app = FastAPI(title="Indian Stocks Expert API - Simple Test")

@app.get("/")
async def root():
    return {
        "message": "Indian Stocks Expert API is running!",
        "status": "active",
        "azure_configured": bool(os.getenv("AZURE_OPENAI_API_KEY")),
        "database_configured": bool(os.getenv("DATABASE_URL"))
    }

@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)