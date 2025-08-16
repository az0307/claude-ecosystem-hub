#!/usr/bin/env python3
"""
Simple AutoBoros.ai Test - Web Server Only
Minimal version for testing without Redis dependencies
"""

import asyncio
import sys
import os
from pathlib import Path
import uvicorn
import logging

# Add project to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)

logger = logging.getLogger(__name__)

async def main():
    """Simple test launcher"""
    try:
        print("AutoBoros.ai Simple Test")
        print("========================")
        
        # Create directories
        dirs = ['logs', 'data', 'web/static', 'web/templates']
        for dir_path in dirs:
            Path(dir_path).mkdir(parents=True, exist_ok=True)
        
        print("Starting web server...")
        print("Access at: http://localhost:8000")
        print("API docs:  http://localhost:8000/api/docs")
        print("========================")
        
        # Import and run web app
        from web.app import app
        
        config = uvicorn.Config(
            app=app,
            host="0.0.0.0",
            port=8000,
            log_level="info",
            access_log=True
        )
        
        server = uvicorn.Server(config)
        await server.serve()
        
    except KeyboardInterrupt:
        print("\nShutdown requested")
    except Exception as e:
        logger.error(f"Error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    if sys.platform.startswith('win'):
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\nStopped")
        sys.exit(0)