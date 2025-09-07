#!/usr/bin/env python3
"""
🎤 Speech AI v2.0 - Main Application Entry Point
CUDA-accelerated conversational AI with React frontend
"""

import asyncio
import logging
import uvicorn
from api.main import app
from utils.logging_config import setup_logging

# Configure logging
setup_logging()
logger = logging.getLogger(__name__)

async def main():
    """Main application entry point"""
    print("\n" + "="*70)
    print("🎤 SPEECH AI v2.0 - REACT FRONTEND")
    print("="*70)
    print("🚀 Dynamic responses • CUDA acceleration • Modern React UI")
    
    print(f"\n🌐 Starting Speech AI server...")
    print(f"📍 API Server: http://localhost:8000")
    print(f"📍 Frontend: http://localhost:3000")
    print(f"🎯 Features:")
    print(f"   • CUDA-accelerated voice processing")
    print(f"   • Dynamic AI responses with Ollama")
    print(f"   • Real-time WebSocket communication")
    print(f"   • Modern React UI with Material Design")
    print(f"\n⚡ Press Ctrl+C to stop\n")
    
    # Launch FastAPI server
    config = uvicorn.Config(
        app=app,
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info"
    )
    server = uvicorn.Server(config)
    await server.serve()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Shutting down gracefully...")
    except Exception as e:
        logger.error(f"Application error: {e}")
        print(f"\n❌ Error: {e}")