"""
Enhanced MCP Integration for Claude Code Ecosystem Hub
Comprehensive integration with top MCP servers and best-of platforms
"""

import asyncio
import aiohttp
import json
import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import os
from pathlib import Path

logger = logging.getLogger(__name__)

@dataclass
class MCPServerConfig:
    name: str
    description: str
    endpoint: str
    category: str
    auth_required: bool = False
    api_key: Optional[str] = None
    capabilities: List[str] = None
    priority: int = 1  # 1=highest, 5=lowest
    status: str = "inactive"
    
    def __post_init__(self):
        if self.capabilities is None:
            self.capabilities = []

class EnhancedMCPIntegrator:
    """Enhanced MCP integration with comprehensive server support"""
    
    def __init__(self):
        self.servers: Dict[str, MCPServerConfig] = {}
        self.active_connections: Dict[str, Any] = {}
        self.session: Optional[aiohttp.ClientSession] = None
        self.init_official_servers()
        self.init_enterprise_servers()
        self.init_productivity_servers()
        self.init_development_servers()
        
    def init_official_servers(self):
        """Initialize official MCP servers"""
        official_servers = [
            MCPServerConfig(
                name="github",
                description="Interact with GitHub repositories, issues, and code",
                endpoint="https://api.github.com",
                category="official",
                auth_required=True,
                capabilities=["repositories", "issues", "pull_requests", "code_analysis"],
                priority=1
            ),
            MCPServerConfig(
                name="stripe",
                description="Interact with Stripe payment processing API",
                endpoint="https://api.stripe.com",
                category="official",
                auth_required=True,
                capabilities=["payments", "customers", "subscriptions", "analytics"],
                priority=1
            ),
            MCPServerConfig(
                name="twilio",
                description="Send messages, manage phone numbers, configure account",
                endpoint="https://api.twilio.com",
                category="official",
                auth_required=True,
                capabilities=["sms", "voice", "messaging", "phone_numbers"],
                priority=1
            ),
            MCPServerConfig(
                name="zapier",
                description="Connect AI agents to 8,000+ apps instantly",
                endpoint="https://nla.zapier.com/api/v1",
                category="official",
                auth_required=True,
                capabilities=["automation", "triggers", "actions", "webhooks"],
                priority=1
            )
        ]
        
        for server in official_servers:
            self.servers[server.name] = server
    
    def init_enterprise_servers(self):
        """Initialize enterprise MCP servers"""
        enterprise_servers = [
            MCPServerConfig(
                name="microsoft_azure",
                description="Microsoft Azure cloud services integration",
                endpoint="https://management.azure.com",
                category="enterprise",
                auth_required=True,
                capabilities=["compute", "storage", "databases", "ai_services"],
                priority=1
            ),
            MCPServerConfig(
                name="aws_core",
                description="Amazon Web Services core management",
                endpoint="https://aws.amazon.com/api",
                category="enterprise",
                auth_required=True,
                capabilities=["ec2", "s3", "lambda", "rds", "cloudformation"],
                priority=1
            ),
            MCPServerConfig(
                name="google_cloud",
                description="Google Cloud Platform services",
                endpoint="https://cloud.google.com/api",
                category="enterprise",
                auth_required=True,
                capabilities=["compute", "storage", "ml", "databases"],
                priority=1
            ),
            MCPServerConfig(
                name="salesforce",
                description="Salesforce CRM and automation platform",
                endpoint="https://api.salesforce.com",
                category="enterprise",
                auth_required=True,
                capabilities=["crm", "sales", "marketing", "analytics"],
                priority=1
            )
        ]
        
        for server in enterprise_servers:
            self.servers[server.name] = server
    
    def init_productivity_servers(self):
        """Initialize productivity and workflow MCP servers"""
        productivity_servers = [
            MCPServerConfig(
                name="notion",
                description="Official Notion workspace management",
                endpoint="https://api.notion.com",
                category="productivity",
                auth_required=True,
                capabilities=["databases", "pages", "blocks", "users"],
                priority=2
            ),
            MCPServerConfig(
                name="slack",
                description="Slack team communication platform",
                endpoint="https://slack.com/api",
                category="productivity",
                auth_required=True,
                capabilities=["messaging", "channels", "users", "files"],
                priority=2
            ),
            MCPServerConfig(
                name="plane",
                description="Automate project management, work items, cycles",
                endpoint="https://api.plane.so",
                category="productivity",
                auth_required=True,
                capabilities=["projects", "issues", "cycles", "modules"],
                priority=2
            ),
            MCPServerConfig(
                name="routine",
                description="Interact with calendars, tasks, notes",
                endpoint="https://api.routine.co",
                category="productivity",
                auth_required=True,
                capabilities=["calendar", "tasks", "notes", "planning"],
                priority=2
            ),
            MCPServerConfig(
                name="make",
                description="Turn scenarios into callable tools for AI assistants",
                endpoint="https://us1.make.com/api/v2",
                category="productivity",
                auth_required=True,
                capabilities=["automation", "scenarios", "webhooks", "integrations"],
                priority=2
            )
        ]
        
        for server in productivity_servers:
            self.servers[server.name] = server
    
    def init_development_servers(self):
        """Initialize development and infrastructure MCP servers"""
        development_servers = [
            MCPServerConfig(
                name="docker",
                description="Docker container management and registry",
                endpoint="https://hub.docker.com/v2",
                category="development",
                auth_required=True,
                capabilities=["containers", "images", "registry", "compose"],
                priority=2
            ),
            MCPServerConfig(
                name="kubernetes",
                description="Kubernetes cluster management and orchestration",
                endpoint="https://kubernetes.default.svc",
                category="development",
                auth_required=True,
                capabilities=["pods", "services", "deployments", "monitoring"],
                priority=2
            ),
            MCPServerConfig(
                name="circleci",
                description="Enable AI agents to fix build failures",
                endpoint="https://circleci.com/api/v2",
                category="development",
                auth_required=True,
                capabilities=["builds", "pipelines", "workflows", "artifacts"],
                priority=3
            ),
            MCPServerConfig(
                name="postgresql",
                description="PostgreSQL database management and queries",
                endpoint="postgresql://localhost:5432",
                category="development",
                auth_required=True,
                capabilities=["queries", "schema", "backup", "monitoring"],
                priority=2
            ),
            MCPServerConfig(
                name="redis",
                description="Redis cache and data structure management",
                endpoint="redis://localhost:6379",
                category="development",
                auth_required=False,
                capabilities=["cache", "data_structures", "pub_sub", "streams"],
                priority=2
            )
        ]
        
        for server in development_servers:
            self.servers[server.name] = server
    
    async def initialize_session(self):
        """Initialize HTTP session for MCP communications"""
        if not self.session:
            connector = aiohttp.TCPConnector(limit=100, limit_per_host=10)
            timeout = aiohttp.ClientTimeout(total=30)
            self.session = aiohttp.ClientSession(
                connector=connector,
                timeout=timeout,
                headers={
                    'User-Agent': 'Claude-Ecosystem-Hub/1.0.0',
                    'Accept': 'application/json'
                }
            )
    
    async def connect_server(self, server_name: str, api_key: Optional[str] = None) -> Dict[str, Any]:
        """Connect to a specific MCP server"""
        if server_name not in self.servers:
            return {"success": False, "error": f"Server {server_name} not found"}
        
        server = self.servers[server_name]
        
        # Set API key if provided
        if api_key:
            server.api_key = api_key
        
        try:
            await self.initialize_session()
            
            # Test connection with health check
            headers = {}
            if server.auth_required and server.api_key:
                headers['Authorization'] = f'Bearer {server.api_key}'
            
            async with self.session.get(
                f"{server.endpoint}/health",
                headers=headers
            ) as response:
                if response.status == 200:
                    server.status = "active"
                    self.active_connections[server_name] = {
                        "connected_at": datetime.now().isoformat(),
                        "endpoint": server.endpoint,
                        "capabilities": server.capabilities
                    }
                    return {
                        "success": True,
                        "server": server_name,
                        "capabilities": server.capabilities,
                        "status": "connected"
                    }
                else:
                    server.status = "error"
                    return {
                        "success": False,
                        "server": server_name,
                        "error": f"Connection failed with status {response.status}"
                    }
        
        except Exception as e:
            server.status = "error"
            logger.error(f"Failed to connect to {server_name}: {e}")
            return {
                "success": False,
                "server": server_name,
                "error": str(e)
            }
    
    async def execute_command(self, server_name: str, command: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Execute a command on a specific MCP server"""
        if server_name not in self.servers:
            return {"success": False, "error": f"Server {server_name} not found"}
        
        if server_name not in self.active_connections:
            return {"success": False, "error": f"Server {server_name} not connected"}
        
        server = self.servers[server_name]
        
        try:
            await self.initialize_session()
            
            headers = {'Content-Type': 'application/json'}
            if server.auth_required and server.api_key:
                headers['Authorization'] = f'Bearer {server.api_key}'
            
            payload = {
                "command": command,
                "parameters": params or {},
                "timestamp": datetime.now().isoformat()
            }
            
            async with self.session.post(
                f"{server.endpoint}/execute",
                json=payload,
                headers=headers
            ) as response:
                result = await response.json()
                return {
                    "success": response.status == 200,
                    "server": server_name,
                    "command": command,
                    "result": result,
                    "status_code": response.status
                }
        
        except Exception as e:
            logger.error(f"Command execution failed on {server_name}: {e}")
            return {
                "success": False,
                "server": server_name,
                "command": command,
                "error": str(e)
            }
    
    async def batch_connect(self, server_names: List[str], api_keys: Dict[str, str] = None) -> Dict[str, Any]:
        """Connect to multiple MCP servers simultaneously"""
        if not api_keys:
            api_keys = {}
        
        tasks = []
        for server_name in server_names:
            api_key = api_keys.get(server_name)
            tasks.append(self.connect_server(server_name, api_key))
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        summary = {
            "total_attempted": len(server_names),
            "successful_connections": 0,
            "failed_connections": 0,
            "results": {}
        }
        
        for i, result in enumerate(results):
            server_name = server_names[i]
            if isinstance(result, Exception):
                summary["results"][server_name] = {
                    "success": False,
                    "error": str(result)
                }
                summary["failed_connections"] += 1
            else:
                summary["results"][server_name] = result
                if result.get("success"):
                    summary["successful_connections"] += 1
                else:
                    summary["failed_connections"] += 1
        
        return summary
    
    async def discover_capabilities(self, server_name: str) -> Dict[str, Any]:
        """Discover available capabilities for a specific server"""
        if server_name not in self.active_connections:
            return {"error": f"Server {server_name} not connected"}
        
        server = self.servers[server_name]
        
        try:
            await self.initialize_session()
            
            headers = {}
            if server.auth_required and server.api_key:
                headers['Authorization'] = f'Bearer {server.api_key}'
            
            async with self.session.get(
                f"{server.endpoint}/capabilities",
                headers=headers
            ) as response:
                if response.status == 200:
                    capabilities = await response.json()
                    # Update server capabilities
                    server.capabilities = capabilities.get('capabilities', server.capabilities)
                    return {
                        "success": True,
                        "server": server_name,
                        "capabilities": capabilities
                    }
                else:
                    return {
                        "success": False,
                        "server": server_name,
                        "error": f"Discovery failed with status {response.status}"
                    }
        
        except Exception as e:
            logger.error(f"Capability discovery failed for {server_name}: {e}")
            return {
                "success": False,
                "server": server_name,
                "error": str(e)
            }
    
    def get_servers_by_category(self, category: str) -> List[MCPServerConfig]:
        """Get all servers in a specific category"""
        return [server for server in self.servers.values() if server.category == category]
    
    def get_active_servers(self) -> List[MCPServerConfig]:
        """Get all currently active servers"""
        return [server for server in self.servers.values() if server.status == "active"]
    
    def get_server_status(self) -> Dict[str, Any]:
        """Get comprehensive status of all servers"""
        status = {
            "total_servers": len(self.servers),
            "active_connections": len(self.active_connections),
            "by_category": {},
            "by_status": {},
            "servers": {}
        }
        
        for server in self.servers.values():
            # Count by category
            if server.category not in status["by_category"]:
                status["by_category"][server.category] = 0
            status["by_category"][server.category] += 1
            
            # Count by status
            if server.status not in status["by_status"]:
                status["by_status"][server.status] = 0
            status["by_status"][server.status] += 1
            
            # Individual server status
            status["servers"][server.name] = {
                "name": server.name,
                "description": server.description,
                "category": server.category,
                "status": server.status,
                "capabilities": server.capabilities,
                "priority": server.priority,
                "connected": server.name in self.active_connections
            }
        
        return status
    
    async def auto_connect_priority_servers(self) -> Dict[str, Any]:
        """Automatically connect to highest priority servers"""
        priority_servers = [
            server.name for server in self.servers.values() 
            if server.priority == 1 and not server.auth_required
        ]
        
        return await self.batch_connect(priority_servers)
    
    async def health_check_all(self) -> Dict[str, Any]:
        """Perform health check on all active connections"""
        results = {}
        
        for server_name in self.active_connections.keys():
            server = self.servers[server_name]
            
            try:
                await self.initialize_session()
                
                headers = {}
                if server.auth_required and server.api_key:
                    headers['Authorization'] = f'Bearer {server.api_key}'
                
                start_time = datetime.now()
                async with self.session.get(
                    f"{server.endpoint}/health",
                    headers=headers
                ) as response:
                    end_time = datetime.now()
                    response_time = (end_time - start_time).total_seconds()
                    
                    results[server_name] = {
                        "status": "healthy" if response.status == 200 else "unhealthy",
                        "response_time": response_time,
                        "status_code": response.status,
                        "last_checked": end_time.isoformat()
                    }
            
            except Exception as e:
                results[server_name] = {
                    "status": "error",
                    "error": str(e),
                    "last_checked": datetime.now().isoformat()
                }
        
        return results
    
    async def close(self):
        """Close all connections and cleanup"""
        if self.session:
            await self.session.close()
        
        self.active_connections.clear()
        for server in self.servers.values():
            if server.status == "active":
                server.status = "inactive"
    
    def export_configuration(self, file_path: str):
        """Export server configuration to JSON file"""
        config_data = {
            "servers": {name: asdict(server) for name, server in self.servers.items()},
            "active_connections": self.active_connections,
            "exported_at": datetime.now().isoformat()
        }
        
        with open(file_path, 'w') as f:
            json.dump(config_data, f, indent=2)
    
    def import_configuration(self, file_path: str):
        """Import server configuration from JSON file"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Configuration file not found: {file_path}")
        
        with open(file_path, 'r') as f:
            config_data = json.load(f)
        
        for name, server_data in config_data.get("servers", {}).items():
            self.servers[name] = MCPServerConfig(**server_data)

# Global instance for the ecosystem
enhanced_mcp = EnhancedMCPIntegrator()

# Usage example and integration helpers
async def quick_setup_demo():
    """Quick setup demonstration"""
    try:
        # Auto-connect to priority servers
        result = await enhanced_mcp.auto_connect_priority_servers()
        print(f"Auto-connection result: {result}")
        
        # Get overall status
        status = enhanced_mcp.get_server_status()
        print(f"System status: {status}")
        
        # Perform health check
        health = await enhanced_mcp.health_check_all()
        print(f"Health check: {health}")
        
    except Exception as e:
        logger.error(f"Demo setup failed: {e}")
    finally:
        await enhanced_mcp.close()

if __name__ == "__main__":
    # Run demo
    asyncio.run(quick_setup_demo())