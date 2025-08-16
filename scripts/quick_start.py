#!/usr/bin/env python3
"""
AutoBoros.ai Quick Start Script
Simplified launcher for development and testing
"""

import asyncio
import logging
import os
import sys
import subprocess
import time
from pathlib import Path
from typing import List, Dict, Any
import json

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

class QuickStart:
    """Quick start manager for AutoBoros.ai"""
    
    def __init__(self):
        self.project_root = project_root
        self.processes = []
        
    def print_banner(self):
        """Print welcome banner"""
        print("\n" + "=" * 80)
        print("🚀 AutoBoros.ai Quick Start")
        print("   AI-Powered Business Orchestration Platform")
        print("=" * 80)
    
    def check_dependencies(self) -> bool:
        """Check if required dependencies are available"""
        print("\n🔍 Checking dependencies...")
        
        # Check Python packages
        required_packages = [
            'fastapi', 'uvicorn', 'redis', 'pydantic', 'asyncio'
        ]
        
        missing_packages = []
        for package in required_packages:
            try:
                __import__(package)
                print(f"   ✅ {package}")
            except ImportError:
                print(f"   ❌ {package} (missing)")
                missing_packages.append(package)
        
        if missing_packages:
            print(f"\n⚠️  Missing packages: {', '.join(missing_packages)}")
            print("   Run: pip install -r requirements.txt")
            return False
        
        # Check Redis (optional for quick start)
        try:
            import redis
            r = redis.Redis(host='localhost', port=6379, db=0, socket_timeout=1)
            r.ping()
            print("   ✅ Redis server (running)")
            self.redis_available = True
        except:
            print("   ⚠️  Redis server (not running - using in-memory mode)")
            self.redis_available = False
        
        return True
    
    def create_directories(self):
        """Create required directories"""
        print("\n📁 Creating directories...")
        
        dirs = [
            'logs',
            'data', 
            'web/static',
            'web/templates',
            'config'
        ]
        
        for dir_path in dirs:
            full_path = self.project_root / dir_path
            full_path.mkdir(parents=True, exist_ok=True)
            print(f"   ✅ {dir_path}")
    
    def create_sample_config(self):
        """Create sample configuration files"""
        print("\n⚙️  Creating sample configuration...")
        
        # Create environment file if it doesn't exist
        env_file = self.project_root / '.env'
        if not env_file.exists():
            env_content = f"""# AutoBoros.ai Configuration
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=INFO

# Redis (optional for quick start)
REDIS_URL=redis://localhost:6379/0

# Web Server
WEB_HOST=0.0.0.0
WEB_PORT=8000
AUTO_RELOAD=true

# Features
ENABLE_CAMPAIGN_ENGINE=true
ENABLE_MONETIZATION_ENGINE=true
MOCK_EXTERNAL_APIS=true
"""
            env_file.write_text(env_content)
            print("   ✅ .env file created")
        else:
            print("   ✅ .env file exists")
        
        # Create basic system config
        config_file = self.project_root / 'config/system.json'
        if not config_file.exists():
            config_content = {
                "system": {
                    "name": "AutoBoros.ai",
                    "version": "1.0.0",
                    "environment": "development"
                },
                "agents": {
                    "max_concurrent": 10,
                    "default_timeout": 300,
                    "auto_register_defaults": True
                },
                "workflows": {
                    "max_concurrent": 5,
                    "execution_timeout": 1800
                },
                "content_engine": {
                    "mock_ai_responses": True,
                    "cache_enabled": True
                },
                "monetization_engine": {
                    "demo_mode": True,
                    "mock_financial_data": True
                }
            }
            
            with open(config_file, 'w') as f:
                json.dump(config_content, f, indent=2)
            print("   ✅ system.json created")
        else:
            print("   ✅ system.json exists")
    
    def show_startup_options(self) -> str:
        """Show startup options and get user choice"""
        print("\n🎯 Choose startup mode:")
        print("   1. Full System    - Complete AutoBoros.ai system with all components")
        print("   2. Web Only       - Just the web interface and API")
        print("   3. Demo Mode      - Quick demo with sample data")
        print("   4. Development    - Development mode with debugging")
        
        while True:
            choice = input("\nEnter choice (1-4) [1]: ").strip() or "1"
            if choice in ['1', '2', '3', '4']:
                return choice
            print("Invalid choice. Please enter 1, 2, 3, or 4.")
    
    async def start_full_system(self):
        """Start the complete AutoBoros.ai system"""
        print("\n🚀 Starting full AutoBoros.ai system...")
        
        try:
            # Import and start system components
            from scripts.start_system import AutoBorosSystemManager
            
            system_manager = AutoBorosSystemManager()
            
            # Initialize components
            success = await system_manager.initialize_components()
            if not success:
                print("❌ Failed to initialize system components")
                return False
            
            print("✅ System components initialized")
            
            # Start web server in background
            self.start_web_server_background()
            
            print("\n🎉 AutoBoros.ai is running!")
            self.show_access_info()
            
            # Run monitoring loop
            await system_manager.run_monitoring_loop()
            
            return True
            
        except KeyboardInterrupt:
            print("\n🛑 Shutdown requested")
            return True
        except Exception as e:
            logger.error(f"Failed to start full system: {e}")
            return False
    
    def start_web_only(self):
        """Start only the web interface"""
        print("\n🌐 Starting AutoBoros.ai web interface...")
        
        try:
            import uvicorn
            from web.app import app
            
            print("✅ Web server starting...")
            
            self.show_access_info()
            
            uvicorn.run(
                app,
                host="0.0.0.0",
                port=8000,
                reload=True,
                log_level="info"
            )
            
        except KeyboardInterrupt:
            print("\n🛑 Shutdown requested")
        except Exception as e:
            logger.error(f"Failed to start web server: {e}")
    
    async def start_demo_mode(self):
        """Start in demo mode with sample data"""
        print("\n🎭 Starting AutoBoros.ai in demo mode...")
        
        try:
            # Set demo environment variables
            os.environ['MOCK_EXTERNAL_APIS'] = 'true'
            os.environ['DEMO_MODE'] = 'true'
            
            # Start full system
            await self.start_full_system()
            
        except Exception as e:
            logger.error(f"Failed to start demo mode: {e}")
    
    async def start_development_mode(self):
        """Start in development mode"""
        print("\n🔧 Starting AutoBoros.ai in development mode...")
        
        try:
            # Set development environment variables
            os.environ['DEBUG'] = 'true'
            os.environ['LOG_LEVEL'] = 'DEBUG'
            os.environ['AUTO_RELOAD'] = 'true'
            
            # Start full system
            await self.start_full_system()
            
        except Exception as e:
            logger.error(f"Failed to start development mode: {e}")
    
    def start_web_server_background(self):
        """Start web server as background process"""
        try:
            import threading
            import uvicorn
            from web.app import app
            
            def run_server():
                uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
            
            server_thread = threading.Thread(target=run_server, daemon=True)
            server_thread.start()
            
            # Wait a moment for server to start
            time.sleep(2)
            
        except Exception as e:
            logger.error(f"Failed to start background web server: {e}")
    
    def show_access_info(self):
        """Show access information"""
        print("\n🔗 Access Information:")
        print("   Dashboard:      http://localhost:8000")
        print("   API Docs:       http://localhost:8000/api/docs")
        print("   Health Check:   http://localhost:8000/api/health")
        print("   System Status:  http://localhost:8000/api/status")
        
        print("\n📝 Quick API Examples:")
        print("   List Agents:    GET /api/agents")
        print("   Create Workflow: POST /api/workflows/create")
        print("   Send Message:   POST /api/messages/send")
        
        print("\n💡 Tips:")
        print("   - Use the web dashboard for interactive management")
        print("   - Check /api/docs for complete API documentation") 
        print("   - Monitor system health at /api/health")
        print("   - Press Ctrl+C to stop the system")
    
    def show_next_steps(self):
        """Show next steps after startup"""
        print("\n🎯 Next Steps:")
        print("   1. Open http://localhost:8000 in your browser")
        print("   2. Explore the dashboard and API documentation")
        print("   3. Register custom agents via the API")
        print("   4. Create and execute workflows")
        print("   5. Start content campaigns")
        print("   6. Monitor revenue opportunities")
        
        print("\n📚 Documentation:")
        print("   - README.md - Overview and architecture")
        print("   - /api/docs - Interactive API documentation")
        print("   - config/ - Configuration examples")
        
        print("\n🤝 Support:")
        print("   - Check logs/ directory for debugging")
        print("   - Use /api/health for system diagnostics")
        print("   - Review configuration in .env file")

async def main():
    """Main quick start function"""
    quick_start = QuickStart()
    
    try:
        quick_start.print_banner()
        
        # Check dependencies
        if not quick_start.check_dependencies():
            print("\n❌ Dependency check failed. Please install missing packages.")
            return 1
        
        # Create directories and config
        quick_start.create_directories()
        quick_start.create_sample_config()
        
        # Get user choice
        choice = quick_start.show_startup_options()
        
        # Start based on choice
        if choice == '1':
            await quick_start.start_full_system()
        elif choice == '2':
            quick_start.start_web_only()
        elif choice == '3':
            await quick_start.start_demo_mode()
        elif choice == '4':
            await quick_start.start_development_mode()
        
        quick_start.show_next_steps()
        
        return 0
        
    except KeyboardInterrupt:
        print("\n\n🛑 Quick start cancelled by user")
        return 0
    except Exception as e:
        logger.error(f"Quick start failed: {e}")
        return 1

if __name__ == "__main__":
    # Set up proper event loop for Windows
    if sys.platform.startswith('win'):
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n🛑 Interrupted")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)