#!/usr/bin/env python3
"""
AutoBoros.ai Web Server Startup Script
Standalone web server launcher with development and production modes
"""

import asyncio
import logging
import os
import sys
from pathlib import Path
import uvicorn
from typing import Dict, Any

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

class AutoBorosWebServer:
    """AutoBoros.ai web server manager"""
    
    def __init__(self):
        self.environment = os.getenv('ENVIRONMENT', 'development')
        self.host = os.getenv('WEB_HOST', '0.0.0.0')
        self.port = int(os.getenv('WEB_PORT', '8000'))
        self.reload = os.getenv('AUTO_RELOAD', 'true').lower() == 'true' and self.environment == 'development'
        self.workers = int(os.getenv('WORKER_PROCESSES', '1' if self.environment == 'development' else '4'))
        
        # Ensure required directories exist
        self._create_directories()
    
    def _create_directories(self):
        """Create necessary directories"""
        dirs = ['logs', 'data', 'web/static', 'web/templates']
        
        for dir_path in dirs:
            Path(dir_path).mkdir(parents=True, exist_ok=True)
    
    def get_uvicorn_config(self) -> Dict[str, Any]:
        """Get Uvicorn configuration based on environment"""
        config = {
            "app": "web.app:app",
            "host": self.host,
            "port": self.port,
            "log_level": "info",
            "access_log": True,
        }
        
        if self.environment == 'development':
            config.update({
                "reload": self.reload,
                "reload_dirs": [str(project_root)],
                "reload_includes": ["*.py", "*.yaml", "*.yml", "*.json"],
                "reload_excludes": ["*.log", "*.pid", "__pycache__/*"],
                "log_level": "debug"
            })
        else:
            config.update({
                "workers": self.workers,
                "worker_class": "uvicorn.workers.UvicornWorker",
                "keepalive": 2,
                "max_requests": 1000,
                "max_requests_jitter": 100,
                "preload_app": True
            })
        
        return config
    
    def print_startup_banner(self):
        """Print startup banner with system information"""
        print("\n🤖 AutoBoros.ai Web Server")
        print("=" * 60)
        print(f"Environment: {self.environment}")
        print(f"Host: {self.host}")
        print(f"Port: {self.port}")
        print(f"Workers: {self.workers}")
        print(f"Auto-reload: {'Enabled' if self.reload else 'Disabled'}")
        print("=" * 60)
        
        print("\n🔗 Access Points:")
        base_url = f"http://{self.host}:{self.port}"
        print(f"   Dashboard:        {base_url}")
        print(f"   API Docs:         {base_url}/api/docs")
        print(f"   Health Check:     {base_url}/api/health")
        print(f"   System Status:    {base_url}/api/status")
        print(f"   Agents:           {base_url}/api/agents")
        print(f"   Workflows:        {base_url}/api/workflows")
        
        print("\n📱 WebSocket:")
        ws_url = f"ws://{self.host}:{self.port}/ws/{{client_id}}"
        print(f"   WebSocket URL:    {ws_url}")
        
        print("\n🎯 Features Available:")
        print("   ✅ Agent Orchestration")
        print("   ✅ Workflow Management") 
        print("   ✅ Content Campaign Engine")
        print("   ✅ Revenue Optimization")
        print("   ✅ Real-time Monitoring")
        print("   ✅ WebSocket Communication")
        
        if self.environment == 'development':
            print("\n🔧 Development Mode:")
            print("   ✅ Auto-reload enabled")
            print("   ✅ Debug logging")
            print("   ✅ CORS enabled")
            print("   ⚠️  Not for production use")
        else:
            print("\n🚀 Production Mode:")
            print("   ✅ Multi-worker setup")
            print("   ✅ Performance optimized")
            print("   ✅ Security headers")
            print("   ✅ Request limiting")
        
        print("\n" + "=" * 60)
        print("🎉 Server starting... Press Ctrl+C to stop")
        print("=" * 60 + "\n")
    
    def run(self):
        """Start the web server"""
        self.print_startup_banner()
        
        try:
            config = self.get_uvicorn_config()
            
            if self.environment == 'development':
                # Development mode with reload
                uvicorn.run(**config)
            else:
                # Production mode
                uvicorn.run(**config)
                
        except KeyboardInterrupt:
            print("\n\n🛑 Shutdown requested by user")
            print("✅ AutoBoros.ai web server stopped")
        except Exception as e:
            logger.error(f"Failed to start web server: {e}")
            sys.exit(1)

def main():
    """Main entry point"""
    try:
        # Set up proper event loop for Windows
        if sys.platform.startswith('win'):
            asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
        
        web_server = AutoBorosWebServer()
        web_server.run()
        
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()