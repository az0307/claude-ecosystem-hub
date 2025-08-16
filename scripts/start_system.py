#!/usr/bin/env python3
"""
AutoBoros.ai System Startup Script
Comprehensive system initialization and health checking
"""

import asyncio
import logging
import os
import sys
import time
from pathlib import Path
from typing import Dict, Any, List
import signal
import json

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from core.orchestrator import AutoBorosOrchestrator
from core.message_bus import AutoBorosMessageBus
from engines.campaign.content_engine import CampaignContentEngine
from engines.monetization.revenue_engine import MonetizationEngine

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('logs/startup.log', mode='a')
    ]
)

logger = logging.getLogger(__name__)

class AutoBorosSystemManager:
    """Manages the complete AutoBoros.ai system lifecycle"""
    
    def __init__(self):
        self.components = {}
        self.startup_time = None
        self.shutdown_requested = False
        
        # Component initialization order
        self.component_order = [
            'message_bus',
            'orchestrator', 
            'content_engine',
            'monetization_engine'
        ]
        
        # Health check configuration
        self.health_checks = {
            'message_bus': self._check_message_bus_health,
            'orchestrator': self._check_orchestrator_health,
            'content_engine': self._check_content_engine_health,
            'monetization_engine': self._check_monetization_engine_health
        }
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        # Ensure required directories exist
        self._create_directories()
    
    def _create_directories(self):
        """Create necessary directories"""
        dirs = ['logs', 'data', 'web/static', 'web/templates']
        
        for dir_path in dirs:
            Path(dir_path).mkdir(parents=True, exist_ok=True)
            logger.info(f"Ensured directory exists: {dir_path}")
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logger.info(f"Received signal {signum}, initiating graceful shutdown...")
        self.shutdown_requested = True
    
    async def initialize_components(self) -> bool:
        """Initialize all system components in proper order"""
        logger.info("Starting AutoBoros.ai system initialization...")
        
        try:
            # Load configuration
            config = self._load_configuration()
            
            # Initialize components in order
            for component_name in self.component_order:
                logger.info(f"Initializing {component_name}...")
                
                success = await self._initialize_component(component_name, config)
                if not success:
                    logger.error(f"Failed to initialize {component_name}")
                    return False
                
                logger.info(f"✓ {component_name} initialized successfully")
            
            # Register default agents
            await self._register_default_agents()
            
            # Create default workflows
            await self._create_default_workflows()
            
            # Perform initial health check
            health_status = await self.perform_health_check()
            if not health_status['healthy']:
                logger.warning("System health check failed during startup")
                return False
            
            self.startup_time = time.time()
            logger.info("🚀 AutoBoros.ai system initialization completed successfully!")
            return True
            
        except Exception as e:
            logger.error(f"System initialization failed: {e}")
            return False
    
    def _load_configuration(self) -> Dict[str, Any]:
        """Load system configuration"""
        config = {
            'redis_url': os.getenv('REDIS_URL', 'redis://localhost:6379/0'),
            'database_url': os.getenv('DATABASE_URL', ''),
            'log_level': os.getenv('LOG_LEVEL', 'INFO'),
            'environment': os.getenv('ENVIRONMENT', 'development'),
            'debug': os.getenv('DEBUG', 'false').lower() == 'true'
        }
        
        # Load additional config from file if exists
        config_file = Path('config/system.json')
        if config_file.exists():
            with open(config_file, 'r') as f:
                file_config = json.load(f)
                config.update(file_config)
        
        logger.info(f"Configuration loaded for environment: {config['environment']}")
        return config
    
    async def _initialize_component(self, component_name: str, config: Dict[str, Any]) -> bool:
        """Initialize a specific component"""
        try:
            if component_name == 'message_bus':
                message_bus = AutoBorosMessageBus(
                    redis_url=config['redis_url'],
                    config=config
                )
                await message_bus.initialize()
                self.components['message_bus'] = message_bus
                
            elif component_name == 'orchestrator':
                orchestrator = AutoBorosOrchestrator(config=config)
                await orchestrator.initialize(
                    message_bus=self.components['message_bus']
                )
                self.components['orchestrator'] = orchestrator
                
            elif component_name == 'content_engine':
                content_engine = CampaignContentEngine(config=config)
                self.components['content_engine'] = content_engine
                
            elif component_name == 'monetization_engine':
                monetization_engine = MonetizationEngine(config=config)
                self.components['monetization_engine'] = monetization_engine
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize {component_name}: {e}")
            return False
    
    async def _register_default_agents(self):
        """Register default system agents"""
        default_agents = [
            {
                'name': 'content-creator',
                'role': 'main',
                'department': 'marketing',
                'description': 'Advanced content creation and campaign management',
                'capabilities': ['content_generation', 'campaign_planning', 'seo_optimization'],
                'tools': ['content_engine', 'analytics', 'social_media'],
                'system_prompt': 'You are a specialized content creation agent focused on generating high-quality, engaging content across multiple platforms.',
                'personality_traits': ['creative', 'data_driven', 'brand_conscious']
            },
            {
                'name': 'business-optimizer',
                'role': 'main',
                'department': 'business',
                'description': 'Revenue optimization and business strategy',
                'capabilities': ['revenue_optimization', 'market_analysis', 'financial_modeling'],
                'tools': ['monetization_engine', 'analytics', 'forecasting'],
                'system_prompt': 'You are a business optimization specialist focused on revenue growth, market analysis, and strategic planning.',
                'personality_traits': ['analytical', 'strategic', 'results_oriented']
            },
            {
                'name': 'system-architect',
                'role': 'main',
                'department': 'engineering',
                'description': 'System design and technical architecture',
                'capabilities': ['system_design', 'api_development', 'performance_optimization'],
                'tools': ['orchestrator', 'message_bus', 'monitoring'],
                'system_prompt': 'You are a system architecture expert focused on designing scalable, efficient systems and workflows.',
                'personality_traits': ['systematic', 'detail_oriented', 'innovative']
            }
        ]
        
        orchestrator = self.components['orchestrator']
        message_bus = self.components['message_bus']
        
        for agent_config in default_agents:
            try:
                agent_id = await orchestrator.register_agent(agent_config)
                await message_bus.register_agent({**agent_config, 'id': agent_id})
                logger.info(f"Registered default agent: {agent_config['name']}")
            except Exception as e:
                logger.error(f"Failed to register agent {agent_config['name']}: {e}")
    
    async def _create_default_workflows(self):
        """Create default workflow templates"""
        try:
            orchestrator = self.components['orchestrator']
            
            # The orchestrator already has built-in templates
            # This is where we could create instance-specific workflows
            
            logger.info("Default workflow templates are available")
            
        except Exception as e:
            logger.error(f"Failed to create default workflows: {e}")
    
    async def perform_health_check(self) -> Dict[str, Any]:
        """Perform comprehensive system health check"""
        logger.info("Performing system health check...")
        
        health_status = {
            'healthy': True,
            'timestamp': time.time(),
            'components': {},
            'overall_status': 'healthy',
            'warnings': [],
            'errors': []
        }
        
        for component_name, health_check_func in self.health_checks.items():
            try:
                component_health = await health_check_func()
                health_status['components'][component_name] = component_health
                
                if not component_health.get('healthy', False):
                    health_status['healthy'] = False
                    health_status['overall_status'] = 'unhealthy'
                    health_status['errors'].append(f"{component_name}: {component_health.get('error', 'Unknown error')}")
                
                if component_health.get('warnings'):
                    health_status['warnings'].extend(component_health['warnings'])
                    
            except Exception as e:
                health_status['healthy'] = False
                health_status['overall_status'] = 'unhealthy'
                health_status['errors'].append(f"{component_name}: Health check failed - {e}")
                health_status['components'][component_name] = {
                    'healthy': False,
                    'error': str(e)
                }
        
        # Log health status
        if health_status['healthy']:
            logger.info("✅ System health check passed")
        else:
            logger.error("❌ System health check failed")
            for error in health_status['errors']:
                logger.error(f"  - {error}")
        
        if health_status['warnings']:
            for warning in health_status['warnings']:
                logger.warning(f"  ⚠️ {warning}")
        
        return health_status
    
    async def _check_message_bus_health(self) -> Dict[str, Any]:
        """Check message bus health"""
        message_bus = self.components.get('message_bus')
        if not message_bus:
            return {'healthy': False, 'error': 'Message bus not initialized'}
        
        try:
            # Check Redis connection
            await message_bus.redis_client.ping()
            
            # Check agent registrations
            agent_count = len(message_bus.agents)
            
            # Check for any open circuit breakers
            open_breakers = len([cb for cb in message_bus.circuit_breakers.values() if cb.state == 'open'])
            
            warnings = []
            if open_breakers > 0:
                warnings.append(f"{open_breakers} circuit breakers are open")
            
            return {
                'healthy': True,
                'agent_count': agent_count,
                'open_circuit_breakers': open_breakers,
                'redis_connected': True,
                'warnings': warnings
            }
            
        except Exception as e:
            return {'healthy': False, 'error': str(e)}
    
    async def _check_orchestrator_health(self) -> Dict[str, Any]:
        """Check orchestrator health"""
        orchestrator = self.components.get('orchestrator')
        if not orchestrator:
            return {'healthy': False, 'error': 'Orchestrator not initialized'}
        
        try:
            status = await orchestrator.get_status()
            
            agent_count = status['orchestrator']['total_agents']
            active_agents = status['orchestrator']['active_agents']
            active_workflows = status['orchestrator']['active_workflows']
            
            warnings = []
            if agent_count == 0:
                warnings.append("No agents registered")
            elif active_agents / agent_count < 0.5:
                warnings.append(f"Only {active_agents}/{agent_count} agents are active")
            
            return {
                'healthy': True,
                'total_agents': agent_count,
                'active_agents': active_agents,
                'active_workflows': active_workflows,
                'warnings': warnings
            }
            
        except Exception as e:
            return {'healthy': False, 'error': str(e)}
    
    async def _check_content_engine_health(self) -> Dict[str, Any]:
        """Check content engine health"""
        content_engine = self.components.get('content_engine')
        if not content_engine:
            return {'healthy': False, 'error': 'Content engine not initialized'}
        
        try:
            campaign_count = len(content_engine.campaigns)
            
            return {
                'healthy': True,
                'campaign_count': campaign_count,
                'templates_available': len(content_engine.content_templates)
            }
            
        except Exception as e:
            return {'healthy': False, 'error': str(e)}
    
    async def _check_monetization_engine_health(self) -> Dict[str, Any]:
        """Check monetization engine health"""
        monetization_engine = self.components.get('monetization_engine')
        if not monetization_engine:
            return {'healthy': False, 'error': 'Monetization engine not initialized'}
        
        try:
            product_count = len(monetization_engine.products)
            opportunity_count = len(monetization_engine.revenue_opportunities)
            
            return {
                'healthy': True,
                'product_count': product_count,
                'opportunity_count': opportunity_count
            }
            
        except Exception as e:
            return {'healthy': False, 'error': str(e)}
    
    async def run_monitoring_loop(self):
        """Run continuous monitoring and health checks"""
        logger.info("Starting monitoring loop...")
        
        check_interval = 60  # 1 minute
        last_health_check = 0
        
        while not self.shutdown_requested:
            try:
                current_time = time.time()
                
                # Periodic health check
                if current_time - last_health_check >= check_interval:
                    health_status = await self.perform_health_check()
                    
                    if not health_status['healthy']:
                        logger.error("System health check failed during monitoring")
                        # Could implement alerting here
                    
                    last_health_check = current_time
                
                # Check if any component needs attention
                await self._check_component_status()
                
                await asyncio.sleep(10)  # Check every 10 seconds
                
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                await asyncio.sleep(30)
    
    async def _check_component_status(self):
        """Check individual component status"""
        for component_name, component in self.components.items():
            try:
                if hasattr(component, 'is_running') and not getattr(component, 'is_running', True):
                    logger.warning(f"Component {component_name} is not running")
                
            except Exception as e:
                logger.error(f"Error checking {component_name} status: {e}")
    
    async def shutdown(self):
        """Gracefully shutdown all components"""
        logger.info("Starting graceful shutdown...")
        
        # Shutdown components in reverse order
        for component_name in reversed(self.component_order):
            if component_name in self.components:
                component = self.components[component_name]
                
                try:
                    logger.info(f"Shutting down {component_name}...")
                    
                    if hasattr(component, 'shutdown'):
                        await component.shutdown()
                    
                    logger.info(f"✓ {component_name} shutdown completed")
                    
                except Exception as e:
                    logger.error(f"Error shutting down {component_name}: {e}")
        
        logger.info("✅ AutoBoros.ai system shutdown completed")
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get comprehensive system information"""
        uptime = time.time() - self.startup_time if self.startup_time else 0
        
        return {
            'name': 'AutoBoros.ai',
            'version': '1.0.0',
            'environment': os.getenv('ENVIRONMENT', 'development'),
            'uptime_seconds': uptime,
            'startup_time': self.startup_time,
            'components': list(self.components.keys()),
            'component_count': len(self.components),
            'pid': os.getpid()
        }

async def main():
    """Main startup function"""
    print("🤖 AutoBoros.ai System Startup")
    print("=" * 50)
    
    system_manager = AutoBorosSystemManager()
    
    try:
        # Initialize all components
        success = await system_manager.initialize_components()
        
        if not success:
            logger.error("System initialization failed")
            return 1
        
        # Display system information
        system_info = system_manager.get_system_info()
        print(f"\n🚀 System Information:")
        print(f"   Name: {system_info['name']}")
        print(f"   Version: {system_info['version']}")
        print(f"   Environment: {system_info['environment']}")
        print(f"   Components: {system_info['component_count']}")
        print(f"   PID: {system_info['pid']}")
        
        print(f"\n📊 Component Status:")
        for component_name in system_manager.component_order:
            print(f"   ✅ {component_name}: Running")
        
        print(f"\n🔗 Access Points:")
        print(f"   Web Dashboard: http://localhost:8000")
        print(f"   API Documentation: http://localhost:8000/api/docs")
        print(f"   Health Check: http://localhost:8000/api/health")
        print(f"   System Status: http://localhost:8000/api/status")
        
        print(f"\n🎯 Ready to serve requests!")
        print("   Press Ctrl+C to shutdown gracefully")
        print("=" * 50)
        
        # Run monitoring loop
        await system_manager.run_monitoring_loop()
        
    except KeyboardInterrupt:
        logger.info("Shutdown requested by user")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return 1
    finally:
        # Graceful shutdown
        await system_manager.shutdown()
    
    return 0

if __name__ == "__main__":
    # Set up proper event loop for Windows
    if sys.platform.startswith('win'):
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\nShutdown requested")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)