#!/usr/bin/env python3
"""
Simple AutoBoros.ai Launcher
Windows-compatible startup script
"""

import asyncio
import sys
import os
from pathlib import Path
import logging

# Add project to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

# Set up logging to avoid encoding issues
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)

logger = logging.getLogger(__name__)

async def start_autoboros():
    """Start AutoBoros.ai system"""
    try:
        print("AutoBoros.ai Starting...")
        print("========================")
        
        # Create directories
        dirs = ['logs', 'data', 'web/static', 'web/templates']
        for dir_path in dirs:
            Path(dir_path).mkdir(parents=True, exist_ok=True)
        
        print("Directories created")
        
        # Import and start web server
        import uvicorn
        from web.app import app
        
        print("Web server initializing...")
        print("Access Points:")
        print("  Dashboard: http://localhost:8000")
        print("  API Docs:  http://localhost:8000/api/docs")
        print("  Health:    http://localhost:8000/api/health")
        print("========================")
        print("Press Ctrl+C to stop")
        print("")
        
        # Start the server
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
        logger.error(f"Error starting AutoBoros.ai: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    if sys.platform.startswith('win'):
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    try:
        exit_code = asyncio.run(start_autoboros())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\nStopped")
        sys.exit(0)