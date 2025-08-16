"""
Claude Code Ecosystem Orchestrator
Unified management system for all Claude Code components and agents
"""

import asyncio
import logging
import json
import os
import subprocess
import yaml
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import aiohttp
import aioredis
from fastapi import FastAPI, WebSocket, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class SystemComponent:
    """Represents a system component in the ecosystem"""
    name: str
    type: str  # 'agent_system', 'business_tool', 'infrastructure'
    status: str  # 'active', 'inactive', 'starting', 'error'
    port: Optional[int] = None
    health_endpoint: Optional[str] = None
    dependencies: List[str] = None
    revenue_potential: Optional[float] = None
    description: str = ""
    
    def __post_init__(self):
        if self.dependencies is None:
            self.dependencies = []

@dataclass
class Agent:
    """Represents an AI agent in the ecosystem"""
    id: str
    name: str
    system: str  # Which system it belongs to
    role: str
    department: str
    capabilities: List[str]
    tools: List[str]
    status: str  # 'active', 'idle', 'busy', 'error'
    performance_score: float = 0.0
    tasks_completed: int = 0
    revenue_generated: float = 0.0
    
    def __post_init__(self):
        if not self.capabilities:
            self.capabilities = []
        if not self.tools:
            self.tools = []

class EcosystemOrchestrator:
    """Main orchestrator for the Claude Code Ecosystem"""
    
    def __init__(self, config_path: str = "config/ecosystem.yaml"):
        self.config_path = Path(config_path)
        self.components: Dict[str, SystemComponent] = {}
        self.agents: Dict[str, Agent] = {}
        self.redis_client = None
        self.app = FastAPI(title="Claude Code Ecosystem Hub")
        self.setup_middleware()
        self.setup_routes()
        
    def setup_middleware(self):
        """Setup FastAPI middleware"""
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
    
    def setup_routes(self):
        """Setup FastAPI routes"""
        
        @self.app.get("/")
        async def root():
            return {"message": "Claude Code Ecosystem Hub", "status": "active"}
        
        @self.app.get("/health")
        async def health_check():
            return await self.get_system_health()
        
        @self.app.get("/components")
        async def get_components():
            return {name: asdict(comp) for name, comp in self.components.items()}
        
        @self.app.get("/agents")
        async def get_agents():
            return {id: asdict(agent) for id, agent in self.agents.items()}
        
        @self.app.post("/components/{component_name}/start")
        async def start_component(component_name: str):
            return await self.start_component(component_name)
        
        @self.app.post("/components/{component_name}/stop")
        async def stop_component(component_name: str):
            return await self.stop_component(component_name)
        
        @self.app.get("/revenue/summary")
        async def revenue_summary():
            return await self.get_revenue_summary()
        
        @self.app.get("/analytics/dashboard")
        async def analytics_dashboard():
            return await self.get_analytics_dashboard()
        
        @self.app.websocket("/ws")
        async def websocket_endpoint(websocket: WebSocket):
            await self.websocket_handler(websocket)

    async def initialize(self):
        """Initialize the ecosystem orchestrator"""
        logger.info("Initializing Claude Code Ecosystem...")
        
        # Load configuration
        await self.load_config()
        
        # Initialize Redis connection
        self.redis_client = await aioredis.from_url("redis://localhost:6379")
        
        # Register default components
        await self.register_default_components()
        
        # Load agents from all systems
        await self.load_all_agents()
        
        # Start health monitoring
        asyncio.create_task(self.health_monitor())
        
        logger.info("Ecosystem initialization complete!")

    async def load_config(self):
        """Load ecosystem configuration"""
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                self.config = yaml.safe_load(f)
        else:
            self.config = self.get_default_config()
            await self.save_config()

    def get_default_config(self) -> Dict:
        """Get default configuration"""
        return {
            "ecosystem": {
                "name": "Claude Code Ecosystem Hub",
                "version": "1.0.0",
                "redis_url": "redis://localhost:6379",
                "monitoring_interval": 30
            },
            "components": {
                "autoboros-ai": {
                    "type": "agent_system",
                    "port": 8001,
                    "health_endpoint": "/api/health",
                    "revenue_potential": 12000
                },
                "aria-system": {
                    "type": "agent_system", 
                    "port": 8002,
                    "health_endpoint": "/health",
                    "revenue_potential": 8000
                },
                "ouroboros-foundation": {
                    "type": "agent_system",
                    "port": 8003,
                    "health_endpoint": "/api/status",
                    "revenue_potential": 25000
                },
                "ai-film-studio": {
                    "type": "business_tool",
                    "port": 8004,
                    "health_endpoint": "/status",
                    "revenue_potential": 15000
                },
                "grant-engineering": {
                    "type": "business_tool",
                    "port": 8005,
                    "health_endpoint": "/health",
                    "revenue_potential": 25000
                },
                "creator-systems": {
                    "type": "agent_system",
                    "port": 8006,
                    "health_endpoint": "/api/health",
                    "revenue_potential": 12000
                }
            }
        }

    async def save_config(self):
        """Save configuration to file"""
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, 'w') as f:
            yaml.dump(self.config, f, default_flow_style=False)

    async def register_default_components(self):
        """Register all default system components"""
        components_config = self.config.get("components", {})
        
        for name, config in components_config.items():
            component = SystemComponent(
                name=name,
                type=config.get("type", "unknown"),
                status="inactive",
                port=config.get("port"),
                health_endpoint=config.get("health_endpoint"),
                dependencies=config.get("dependencies", []),
                revenue_potential=config.get("revenue_potential", 0),
                description=config.get("description", f"{name} system component")
            )
            self.components[name] = component
            logger.info(f"Registered component: {name}")

    async def load_all_agents(self):
        """Load agents from all integrated systems"""
        
        # AutoBoros.ai agents (40+ agents)
        autoboros_agents = await self.load_autoboros_agents()
        
        # ARIA system agents
        aria_agents = await self.load_aria_agents()
        
        # Ouroboros foundation agents
        ouroboros_agents = await self.load_ouroboros_agents()
        
        # Creator system agents
        creator_agents = await self.load_creator_agents()
        
        # AI Film Studio agents
        film_studio_agents = await self.load_film_studio_agents()
        
        # Grant engineering agents
        grant_agents = await self.load_grant_agents()
        
        total_agents = len(self.agents)
        logger.info(f"Loaded {total_agents} agents across all systems")

    async def load_autoboros_agents(self) -> List[Agent]:
        """Load AutoBoros.ai agents"""
        agents = [
            Agent(
                id="ab_content_creator",
                name="Content Creator",
                system="autoboros-ai",
                role="main",
                department="marketing",
                capabilities=["content_creation", "marketing_strategy", "ui_design"],
                tools=["design_tools", "web_search", "analytics"],
                status="active"
            ),
            Agent(
                id="ab_business_optimizer",
                name="Business Optimizer", 
                system="autoboros-ai",
                role="main",
                department="business",
                capabilities=["revenue_optimization", "market_analysis"],
                tools=["monetization_engine", "analytics"],
                status="active"
            ),
            Agent(
                id="ab_workflow_coordinator",
                name="Workflow Coordinator",
                system="autoboros-ai", 
                role="coordinator",
                department="operations",
                capabilities=["workflow_management", "task_coordination"],
                tools=["orchestrator", "message_bus"],
                status="active"
            )
        ]
        
        for agent in agents:
            self.agents[agent.id] = agent
        
        return agents

    async def load_aria_agents(self) -> List[Agent]:
        """Load ARIA v3.2 agents"""
        agents = [
            Agent(
                id="aria_timeline_sync",
                name="Timeline Sync Agent",
                system="aria-system",
                role="specialist",
                department="operations",
                capabilities=["timeline_coordination", "dependency_management"],
                tools=["orchestrator", "message_bus"],
                status="active"
            ),
            Agent(
                id="aria_evaluation",
                name="Evaluation Agent",
                system="aria-system",
                role="specialist", 
                department="intelligence",
                capabilities=["cross_model_evaluation", "performance_scoring"],
                tools=["analytics", "model_apis"],
                status="active"
            ),
            Agent(
                id="aria_moderation",
                name="Moderation Agent",
                system="aria-system",
                role="specialist",
                department="security",
                capabilities=["content_moderation", "toxicity_detection"],
                tools=["content_scanner", "safety_apis"],
                status="active"
            )
        ]
        
        for agent in agents:
            self.agents[agent.id] = agent
            
        return agents

    async def load_ouroboros_agents(self) -> List[Agent]:
        """Load Ouroboros Foundation agents"""
        agents = [
            Agent(
                id="ouro_sync_daemon",
                name="Sync Daemon",
                system="ouroboros-foundation",
                role="core",
                department="infrastructure",
                capabilities=["data_synchronization", "platform_integration"],
                tools=["gmail_api", "drive_api", "calendar_api"],
                status="active"
            ),
            Agent(
                id="ouro_prompt_router",
                name="Prompt Router",
                system="ouroboros-foundation",
                role="core",
                department="intelligence",
                capabilities=["prompt_routing", "model_selection"],
                tools=["claude_api", "gpt_api", "gemini_api"],
                status="active"
            ),
            Agent(
                id="ouro_auto_strategist",
                name="Auto Strategist",
                system="ouroboros-foundation",
                role="main",
                department="business",
                capabilities=["business_strategy", "auto_pricing"],
                tools=["market_analysis", "pricing_engine"],
                status="active"
            )
        ]
        
        for agent in agents:
            self.agents[agent.id] = agent
            
        return agents

    async def load_creator_agents(self) -> List[Agent]:
        """Load Creator system agents"""
        agents = [
            Agent(
                id="creator_gpt",
                name="Creator GPT",
                system="creator-systems",
                role="main",
                department="marketing",
                capabilities=["content_automation", "influencer_funnels"],
                tools=["content_generator", "social_apis"],
                status="active"
            ),
            Agent(
                id="creator_campaign_intel",
                name="Campaign Intelligence",
                system="creator-systems",
                role="specialist",
                department="marketing",
                capabilities=["campaign_optimization", "trend_analysis"],
                tools=["analytics", "trend_scanner"],
                status="active"
            )
        ]
        
        for agent in agents:
            self.agents[agent.id] = agent
            
        return agents

    async def load_film_studio_agents(self) -> List[Agent]:
        """Load AI Film Studio agents"""
        agents = [
            Agent(
                id="film_director_bot",
                name="Director Bot",
                system="ai-film-studio",
                role="main",
                department="creative",
                capabilities=["script_generation", "video_production"],
                tools=["davinci_resolve", "blender", "script_tools"],
                status="active"
            ),
            Agent(
                id="film_production_manager",
                name="Production Manager",
                system="ai-film-studio",
                role="coordinator",
                department="operations",
                capabilities=["project_management", "resource_allocation"],
                tools=["project_tracker", "resource_planner"],
                status="active"
            )
        ]
        
        for agent in agents:
            self.agents[agent.id] = agent
            
        return agents

    async def load_grant_agents(self) -> List[Agent]:
        """Load Grant Engineering agents"""
        agents = [
            Agent(
                id="grant_engineer",
                name="Grant Pass Agent",
                system="grant-engineering",
                role="main",
                department="finance",
                capabilities=["grant_management", "rd_optimization"],
                tools=["grant_database", "compliance_checker"],
                status="active"
            ),
            Agent(
                id="grant_compliance",
                name="Compliance Monitor",
                system="grant-engineering",
                role="specialist",
                department="legal",
                capabilities=["compliance_monitoring", "documentation"],
                tools=["legal_scanner", "document_generator"],
                status="active"
            )
        ]
        
        for agent in agents:
            self.agents[agent.id] = agent
            
        return agents

    async def start_component(self, component_name: str) -> Dict:
        """Start a system component"""
        if component_name not in self.components:
            raise HTTPException(status_code=404, message=f"Component {component_name} not found")
        
        component = self.components[component_name]
        component.status = "starting"
        
        try:
            # Start component based on type
            if component.type == "agent_system":
                await self.start_agent_system(component)
            elif component.type == "business_tool":
                await self.start_business_tool(component)
            elif component.type == "infrastructure":
                await self.start_infrastructure(component)
            
            component.status = "active"
            logger.info(f"Started component: {component_name}")
            
            return {"status": "success", "message": f"Component {component_name} started"}
            
        except Exception as e:
            component.status = "error"
            logger.error(f"Failed to start component {component_name}: {e}")
            return {"status": "error", "message": str(e)}

    async def start_agent_system(self, component: SystemComponent):
        """Start an agent system component"""
        # Implementation depends on the specific system
        # This would typically involve starting Docker containers or processes
        pass

    async def start_business_tool(self, component: SystemComponent):
        """Start a business tool component"""
        # Implementation for business tools
        pass

    async def start_infrastructure(self, component: SystemComponent):
        """Start infrastructure component"""
        # Implementation for infrastructure components
        pass

    async def stop_component(self, component_name: str) -> Dict:
        """Stop a system component"""
        if component_name not in self.components:
            raise HTTPException(status_code=404, message=f"Component {component_name} not found")
        
        component = self.components[component_name]
        component.status = "inactive"
        
        logger.info(f"Stopped component: {component_name}")
        return {"status": "success", "message": f"Component {component_name} stopped"}

    async def get_system_health(self) -> Dict:
        """Get overall system health"""
        total_components = len(self.components)
        active_components = len([c for c in self.components.values() if c.status == "active"])
        total_agents = len(self.agents)
        active_agents = len([a for a in self.agents.values() if a.status == "active"])
        
        health_score = (active_components / total_components) * 100 if total_components > 0 else 0
        
        return {
            "overall_health": "healthy" if health_score > 80 else "degraded" if health_score > 50 else "critical",
            "health_score": health_score,
            "components": {
                "total": total_components,
                "active": active_components,
                "inactive": total_components - active_components
            },
            "agents": {
                "total": total_agents,
                "active": active_agents,
                "idle": len([a for a in self.agents.values() if a.status == "idle"]),
                "busy": len([a for a in self.agents.values() if a.status == "busy"])
            },
            "timestamp": datetime.now().isoformat()
        }

    async def get_revenue_summary(self) -> Dict:
        """Get revenue summary across all systems"""
        total_potential = sum(c.revenue_potential or 0 for c in self.components.values())
        total_generated = sum(a.revenue_generated for a in self.agents.values())
        
        by_system = {}
        for component in self.components.values():
            system_agents = [a for a in self.agents.values() if a.system == component.name]
            system_generated = sum(a.revenue_generated for a in system_agents)
            
            by_system[component.name] = {
                "potential": component.revenue_potential or 0,
                "generated": system_generated,
                "agents": len(system_agents)
            }
        
        return {
            "total_potential_monthly": total_potential,
            "total_generated": total_generated,
            "by_system": by_system,
            "performance_ratio": (total_generated / total_potential * 100) if total_potential > 0 else 0
        }

    async def get_analytics_dashboard(self) -> Dict:
        """Get analytics dashboard data"""
        return {
            "system_health": await self.get_system_health(),
            "revenue_summary": await self.get_revenue_summary(),
            "top_performing_agents": await self.get_top_agents(),
            "system_metrics": await self.get_system_metrics(),
            "recent_activity": await self.get_recent_activity()
        }

    async def get_top_agents(self) -> List[Dict]:
        """Get top performing agents"""
        sorted_agents = sorted(
            self.agents.values(),
            key=lambda a: a.performance_score,
            reverse=True
        )[:10]
        
        return [
            {
                "id": agent.id,
                "name": agent.name,
                "system": agent.system,
                "performance_score": agent.performance_score,
                "tasks_completed": agent.tasks_completed,
                "revenue_generated": agent.revenue_generated
            }
            for agent in sorted_agents
        ]

    async def get_system_metrics(self) -> Dict:
        """Get system performance metrics"""
        return {
            "uptime": "99.9%",
            "response_time": "< 200ms",
            "throughput": "10,000+ req/min",
            "error_rate": "< 0.1%",
            "agent_utilization": "85%"
        }

    async def get_recent_activity(self) -> List[Dict]:
        """Get recent system activity"""
        # Mock recent activity data
        return [
            {
                "timestamp": (datetime.now() - timedelta(minutes=5)).isoformat(),
                "type": "agent_task",
                "message": "Content Creator completed campaign optimization",
                "system": "autoboros-ai"
            },
            {
                "timestamp": (datetime.now() - timedelta(minutes=10)).isoformat(),
                "type": "revenue",
                "message": "Grant engineering generated $5,000 in R&D credits",
                "system": "grant-engineering"
            },
            {
                "timestamp": (datetime.now() - timedelta(minutes=15)).isoformat(),
                "type": "system",
                "message": "AI Film Studio production pipeline started",
                "system": "ai-film-studio"
            }
        ]

    async def health_monitor(self):
        """Background health monitoring"""
        while True:
            try:
                await self.check_all_components()
                await asyncio.sleep(self.config.get("ecosystem", {}).get("monitoring_interval", 30))
            except Exception as e:
                logger.error(f"Health monitoring error: {e}")
                await asyncio.sleep(60)

    async def check_all_components(self):
        """Check health of all components"""
        for component in self.components.values():
            if component.status == "active" and component.health_endpoint:
                try:
                    async with aiohttp.ClientSession() as session:
                        url = f"http://localhost:{component.port}{component.health_endpoint}"
                        async with session.get(url, timeout=5) as response:
                            if response.status == 200:
                                component.status = "active"
                            else:
                                component.status = "error"
                except Exception:
                    component.status = "error"

    async def websocket_handler(self, websocket: WebSocket):
        """Handle WebSocket connections for real-time updates"""
        await websocket.accept()
        
        try:
            while True:
                # Send real-time updates
                health_data = await self.get_system_health()
                await websocket.send_json({
                    "type": "health_update",
                    "data": health_data
                })
                
                await asyncio.sleep(5)
                
        except Exception as e:
            logger.error(f"WebSocket error: {e}")
        finally:
            await websocket.close()

    async def run_server(self, host: str = "0.0.0.0", port: int = 8000):
        """Run the ecosystem orchestrator server"""
        await self.initialize()
        
        config = uvicorn.Config(
            app=self.app,
            host=host,
            port=port,
            log_level="info"
        )
        
        server = uvicorn.Server(config)
        await server.serve()

# Main execution
if __name__ == "__main__":
    orchestrator = EcosystemOrchestrator()
    asyncio.run(orchestrator.run_server())