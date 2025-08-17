"""
GitHub Tools Integration for Claude Code Ecosystem Hub
Comprehensive integration with top open-source AI automation and business tools
"""

import asyncio
import aiohttp
import json
import logging
import subprocess
import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

@dataclass
class GitHubTool:
    name: str
    repository: str
    description: str
    category: str
    stars: int
    language: str
    installation_method: str
    integration_type: str  # api, cli, library, framework
    capabilities: List[str]
    priority: int = 1  # 1=highest, 5=lowest
    status: str = "not_installed"
    local_path: Optional[str] = None
    api_endpoint: Optional[str] = None
    
    def __post_init__(self):
        if self.capabilities is None:
            self.capabilities = []

class GitHubToolsIntegrator:
    """Comprehensive integration with top GitHub tools and frameworks"""
    
    def __init__(self):
        self.tools: Dict[str, GitHubTool] = {}
        self.base_install_path = Path("./github-tools")
        self.base_install_path.mkdir(exist_ok=True)
        
        self.init_multi_agent_frameworks()
        self.init_workflow_automation()
        self.init_ai_development_frameworks()
        self.init_coding_tools()
        self.init_web_automation()
        self.init_business_intelligence()
        self.init_enterprise_platforms()
        
    def init_multi_agent_frameworks(self):
        """Initialize multi-agent AI frameworks"""
        frameworks = [
            GitHubTool(
                name="CrewAI",
                repository="crewAIInc/crewAI",
                description="Multi-agent framework with role-playing autonomous AI agents",
                category="multi_agent",
                stars=30000,
                language="Python",
                installation_method="pip install crewai",
                integration_type="framework",
                capabilities=["multi_agent", "workflows", "role_based", "automation"],
                priority=1
            ),
            GitHubTool(
                name="LangGraph",
                repository="langchain-ai/langgraph",
                description="Graph-based LLM workflow orchestration for RAG and multi-agent",
                category="multi_agent",
                stars=25000,
                language="Python",
                installation_method="pip install langgraph",
                integration_type="framework",
                capabilities=["graph_workflows", "rag", "memory", "state_handling"],
                priority=1
            ),
            GitHubTool(
                name="AutoGen",
                repository="microsoft/autogen",
                description="Multi-agent async collaboration framework",
                category="multi_agent",
                stars=35000,
                language="Python",
                installation_method="pip install pyautogen",
                integration_type="framework",
                capabilities=["multi_agent", "chat_apis", "tool_calling", "async"],
                priority=1
            ),
            GitHubTool(
                name="MetaGPT",
                repository="geekan/MetaGPT",
                description="Multi-Agent Framework: Given one line requirement, return PRD, Design, Tasks, Repo",
                category="multi_agent",
                stars=45000,
                language="Python",
                installation_method="pip install metagpt",
                integration_type="framework",
                capabilities=["requirements_analysis", "design", "code_generation", "project_management"],
                priority=1
            ),
            GitHubTool(
                name="OWL",
                repository="CAMEL-AI/camel",
                description="Multi-agent cooperation through browsers, terminals, function calls, and MCP",
                category="multi_agent",
                stars=20000,
                language="Python",
                installation_method="pip install camel-ai",
                integration_type="framework",
                capabilities=["browser_automation", "terminal_access", "mcp_integration", "specialized_agents"],
                priority=1
            )
        ]
        
        for tool in frameworks:
            self.tools[tool.name] = tool
    
    def init_workflow_automation(self):
        """Initialize workflow automation tools"""
        automation_tools = [
            GitHubTool(
                name="n8n",
                repository="n8n-io/n8n",
                description="Open-source workflow automation with 400+ integrations",
                category="workflow",
                stars=50000,
                language="TypeScript",
                installation_method="npm install -g n8n",
                integration_type="api",
                capabilities=["visual_workflows", "integrations", "webhooks", "scheduling"],
                priority=1,
                api_endpoint="http://localhost:5678"
            ),
            GitHubTool(
                name="Zapier Alternative",
                repository="automatisch/automatisch",
                description="Open source Zapier alternative for workflow automation",
                category="workflow",
                stars=15000,
                language="JavaScript",
                installation_method="docker run automatisch/automatisch",
                integration_type="api",
                capabilities=["workflow_automation", "app_integrations", "triggers", "actions"],
                priority=2,
                api_endpoint="http://localhost:3000"
            ),
            GitHubTool(
                name="ActivePieces",
                repository="activepieces/activepieces",
                description="Open source alternative to Zapier for business automation",
                category="workflow",
                stars=12000,
                language="TypeScript",
                installation_method="npm install @activepieces/cli",
                integration_type="api",
                capabilities=["business_automation", "custom_connectors", "visual_builder"],
                priority=2
            )
        ]
        
        for tool in automation_tools:
            self.tools[tool.name] = tool
    
    def init_ai_development_frameworks(self):
        """Initialize AI development frameworks"""
        ai_frameworks = [
            GitHubTool(
                name="LangChain",
                repository="langchain-ai/langchain",
                description="Framework for developing applications powered by LLMs",
                category="ai_framework",
                stars=95000,
                language="Python",
                installation_method="pip install langchain",
                integration_type="library",
                capabilities=["llm_apps", "rag", "agents", "chains", "memory"],
                priority=1
            ),
            GitHubTool(
                name="Haystack",
                repository="deepset-ai/haystack",
                description="Framework for building retrieval-augmented generation (RAG) apps",
                category="ai_framework",
                stars=18000,
                language="Python",
                installation_method="pip install farm-haystack",
                integration_type="library",
                capabilities=["rag", "document_search", "qa_systems", "pipelines"],
                priority=1
            ),
            GitHubTool(
                name="LlamaIndex",
                repository="run-llama/llama_index",
                description="Data framework for LLM applications with advanced indexing",
                category="ai_framework",
                stars=35000,
                language="Python",
                installation_method="pip install llama-index",
                integration_type="library",
                capabilities=["data_indexing", "knowledge_graphs", "vector_stores", "retrieval"],
                priority=1
            ),
            GitHubTool(
                name="TensorZero",
                repository="tensorzero/tensorzero",
                description="Open-source framework for production-grade LLM applications",
                category="ai_framework",
                stars=8000,
                language="Rust",
                installation_method="cargo install tensorzero",
                integration_type="framework",
                capabilities=["llm_gateway", "observability", "optimization", "experimentation"],
                priority=1
            )
        ]
        
        for tool in ai_frameworks:
            self.tools[tool.name] = tool
    
    def init_coding_tools(self):
        """Initialize AI coding and development tools"""
        coding_tools = [
            GitHubTool(
                name="Open Interpreter",
                repository="OpenInterpreter/open-interpreter",
                description="Natural language interface for computers - run code locally",
                category="coding",
                stars=65000,
                language="Python",
                installation_method="pip install open-interpreter",
                integration_type="cli",
                capabilities=["code_execution", "natural_language", "local_execution", "file_operations"],
                priority=1
            ),
            GitHubTool(
                name="PR-Agent",
                repository="Codium-ai/pr-agent",
                description="AI-powered tool for automated PR analysis and feedback",
                category="coding",
                stars=8000,
                language="Python",
                installation_method="pip install pr-agent",
                integration_type="cli",
                capabilities=["pr_analysis", "code_review", "automated_feedback", "github_integration"],
                priority=1
            ),
            GitHubTool(
                name="Aider",
                repository="paul-gauthier/aider",
                description="AI pair programming in your terminal",
                category="coding",
                stars=25000,
                language="Python",
                installation_method="pip install aider-chat",
                integration_type="cli",
                capabilities=["pair_programming", "code_editing", "git_integration", "terminal_interface"],
                priority=1
            ),
            GitHubTool(
                name="Devon",
                repository="entropy-research/devon",
                description="Open source alternative to Devin - AI software engineer",
                category="coding",
                stars=15000,
                language="Python",
                installation_method="pip install devon-agent",
                integration_type="framework",
                capabilities=["autonomous_coding", "debugging", "testing", "deployment"],
                priority=1
            ),
            GitHubTool(
                name="GPT Researcher",
                repository="assafelovic/gpt-researcher",
                description="Autonomous agent for comprehensive research tasks",
                category="coding",
                stars=20000,
                language="Python",
                installation_method="pip install gpt-researcher",
                integration_type="library",
                capabilities=["research_automation", "data_collection", "report_generation", "web_scraping"],
                priority=1
            )
        ]
        
        for tool in coding_tools:
            self.tools[tool.name] = tool
    
    def init_web_automation(self):
        """Initialize web automation tools"""
        web_tools = [
            GitHubTool(
                name="Browser Use",
                repository="browser-use/browser-use",
                description="AI-powered web automation with privacy-friendly local execution",
                category="web_automation",
                stars=12000,
                language="Python",
                installation_method="pip install browser-use",
                integration_type="library",
                capabilities=["web_automation", "ai_driven", "privacy_focused", "local_execution"],
                priority=1
            ),
            GitHubTool(
                name="Playwright",
                repository="microsoft/playwright",
                description="Framework for Web Testing and Automation",
                category="web_automation",
                stars=70000,
                language="TypeScript",
                installation_method="pip install playwright",
                integration_type="library",
                capabilities=["cross_browser", "testing", "automation", "mobile_testing"],
                priority=1
            ),
            GitHubTool(
                name="Selenium",
                repository="SeleniumHQ/selenium",
                description="Web browser automation framework",
                category="web_automation",
                stars=30000,
                language="Python",
                installation_method="pip install selenium",
                integration_type="library",
                capabilities=["browser_automation", "testing", "cross_platform", "mobile_automation"],
                priority=2
            )
        ]
        
        for tool in web_tools:
            self.tools[tool.name] = tool
    
    def init_business_intelligence(self):
        """Initialize business intelligence and data tools"""
        bi_tools = [
            GitHubTool(
                name="Budibase",
                repository="Budibase/budibase",
                description="Platform for creating internal tools with data dashboards",
                category="business_intelligence",
                stars=25000,
                language="JavaScript",
                installation_method="npm install -g @budibase/cli",
                integration_type="api",
                capabilities=["internal_tools", "data_dashboards", "form_handling", "workflow_approvals"],
                priority=1,
                api_endpoint="http://localhost:10000"
            ),
            GitHubTool(
                name="Supabase",
                repository="supabase/supabase",
                description="Open source Firebase alternative with real-time database",
                category="business_intelligence",
                stars=75000,
                language="TypeScript",
                installation_method="npm install -g supabase",
                integration_type="api",
                capabilities=["real_time_database", "authentication", "storage", "edge_functions"],
                priority=1,
                api_endpoint="https://api.supabase.com"
            ),
            GitHubTool(
                name="Grafana",
                repository="grafana/grafana",
                description="Open source analytics and interactive visualization platform",
                category="business_intelligence",
                stars=65000,
                language="Go",
                installation_method="docker run grafana/grafana",
                integration_type="api",
                capabilities=["data_visualization", "dashboards", "alerting", "monitoring"],
                priority=1,
                api_endpoint="http://localhost:3000"
            ),
            GitHubTool(
                name="Apache Superset",
                repository="apache/superset",
                description="Modern data exploration and visualization platform",
                category="business_intelligence",
                stars=65000,
                language="Python",
                installation_method="pip install apache-superset",
                integration_type="api",
                capabilities=["data_exploration", "sql_editor", "visualization", "dashboards"],
                priority=1,
                api_endpoint="http://localhost:8088"
            )
        ]
        
        for tool in bi_tools:
            self.tools[tool.name] = tool
    
    def init_enterprise_platforms(self):
        """Initialize enterprise AI platforms"""
        enterprise_tools = [
            GitHubTool(
                name="AgentDock",
                repository="agentdock/agentdock",
                description="Unified infrastructure for AI agents and automation",
                category="enterprise",
                stars=5000,
                language="Python",
                installation_method="pip install agentdock",
                integration_type="api",
                capabilities=["unified_api", "agent_management", "automation_infrastructure", "production_ready"],
                priority=1,
                api_endpoint="http://localhost:8080"
            ),
            GitHubTool(
                name="Khoj",
                repository="khoj-ai/khoj",
                description="Personal AI assistant for research and knowledge management",
                category="enterprise",
                stars=15000,
                language="Python",
                installation_method="pip install khoj-assistant",
                integration_type="api",
                capabilities=["knowledge_management", "research", "personal_ai", "enterprise_scale"],
                priority=1,
                api_endpoint="http://localhost:42110"
            ),
            GitHubTool(
                name="BabyAGI",
                repository="yoheinakajima/babyagi",
                description="AI-powered task management system",
                category="enterprise",
                stars=20000,
                language="Python",
                installation_method="pip install babyagi",
                integration_type="framework",
                capabilities=["task_management", "autonomous_execution", "goal_oriented", "adaptive_planning"],
                priority=1
            )
        ]
        
        for tool in enterprise_tools:
            self.tools[tool.name] = tool
    
    async def install_tool(self, tool_name: str) -> Dict[str, Any]:
        """Install a specific GitHub tool"""
        if tool_name not in self.tools:
            return {"success": False, "error": f"Tool {tool_name} not found"}
        
        tool = self.tools[tool_name]
        
        try:
            logger.info(f"Installing {tool_name}...")
            
            # Create tool-specific directory
            tool_path = self.base_install_path / tool_name.lower().replace(" ", "_")
            tool_path.mkdir(exist_ok=True)
            
            # Install based on method
            if tool.installation_method.startswith("pip install"):
                process = await asyncio.create_subprocess_shell(
                    tool.installation_method,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                    cwd=tool_path
                )
                stdout, stderr = await process.communicate()
                
                if process.returncode == 0:
                    tool.status = "installed"
                    tool.local_path = str(tool_path)
                    return {
                        "success": True,
                        "tool": tool_name,
                        "path": str(tool_path),
                        "output": stdout.decode()
                    }
                else:
                    return {
                        "success": False,
                        "tool": tool_name,
                        "error": stderr.decode()
                    }
                    
            elif tool.installation_method.startswith("npm install"):
                process = await asyncio.create_subprocess_shell(
                    tool.installation_method,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                    cwd=tool_path
                )
                stdout, stderr = await process.communicate()
                
                if process.returncode == 0:
                    tool.status = "installed"
                    tool.local_path = str(tool_path)
                    return {
                        "success": True,
                        "tool": tool_name,
                        "path": str(tool_path),
                        "output": stdout.decode()
                    }
                else:
                    return {
                        "success": False,
                        "tool": tool_name,
                        "error": stderr.decode()
                    }
                    
            elif tool.installation_method.startswith("git clone"):
                # Clone repository
                clone_cmd = f"git clone https://github.com/{tool.repository}.git {tool_path}"
                process = await asyncio.create_subprocess_shell(
                    clone_cmd,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                stdout, stderr = await process.communicate()
                
                if process.returncode == 0:
                    tool.status = "installed"
                    tool.local_path = str(tool_path)
                    return {
                        "success": True,
                        "tool": tool_name,
                        "path": str(tool_path),
                        "repository": tool.repository
                    }
                else:
                    return {
                        "success": False,
                        "tool": tool_name,
                        "error": stderr.decode()
                    }
            
            elif tool.installation_method.startswith("docker"):
                # Docker installation
                process = await asyncio.create_subprocess_shell(
                    tool.installation_method,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                stdout, stderr = await process.communicate()
                
                if process.returncode == 0:
                    tool.status = "installed"
                    return {
                        "success": True,
                        "tool": tool_name,
                        "container": tool.installation_method,
                        "output": stdout.decode()
                    }
                else:
                    return {
                        "success": False,
                        "tool": tool_name,
                        "error": stderr.decode()
                    }
            
            else:
                return {
                    "success": False,
                    "tool": tool_name,
                    "error": f"Unsupported installation method: {tool.installation_method}"
                }
                
        except Exception as e:
            logger.error(f"Installation failed for {tool_name}: {e}")
            return {
                "success": False,
                "tool": tool_name,
                "error": str(e)
            }
    
    async def batch_install(self, tool_names: List[str]) -> Dict[str, Any]:
        """Install multiple tools simultaneously"""
        tasks = [self.install_tool(name) for name in tool_names]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        summary = {
            "total_attempted": len(tool_names),
            "successful_installs": 0,
            "failed_installs": 0,
            "results": {}
        }
        
        for i, result in enumerate(results):
            tool_name = tool_names[i]
            if isinstance(result, Exception):
                summary["results"][tool_name] = {
                    "success": False,
                    "error": str(result)
                }
                summary["failed_installs"] += 1
            else:
                summary["results"][tool_name] = result
                if result.get("success"):
                    summary["successful_installs"] += 1
                else:
                    summary["failed_installs"] += 1
        
        return summary
    
    async def auto_install_priority_tools(self) -> Dict[str, Any]:
        """Automatically install highest priority tools"""
        priority_tools = [
            tool.name for tool in self.tools.values() 
            if tool.priority == 1 and tool.status == "not_installed"
        ]
        
        return await self.batch_install(priority_tools)
    
    def get_tools_by_category(self, category: str) -> List[GitHubTool]:
        """Get all tools in a specific category"""
        return [tool for tool in self.tools.values() if tool.category == category]
    
    def get_installed_tools(self) -> List[GitHubTool]:
        """Get all currently installed tools"""
        return [tool for tool in self.tools.values() if tool.status == "installed"]
    
    def get_integration_status(self) -> Dict[str, Any]:
        """Get comprehensive integration status"""
        status = {
            "total_tools": len(self.tools),
            "installed_tools": len([t for t in self.tools.values() if t.status == "installed"]),
            "by_category": {},
            "by_status": {},
            "by_language": {},
            "tools": {}
        }
        
        for tool in self.tools.values():
            # Count by category
            if tool.category not in status["by_category"]:
                status["by_category"][tool.category] = 0
            status["by_category"][tool.category] += 1
            
            # Count by status
            if tool.status not in status["by_status"]:
                status["by_status"][tool.status] = 0
            status["by_status"][tool.status] += 1
            
            # Count by language
            if tool.language not in status["by_language"]:
                status["by_language"][tool.language] = 0
            status["by_language"][tool.language] += 1
            
            # Individual tool status
            status["tools"][tool.name] = {
                "name": tool.name,
                "repository": tool.repository,
                "description": tool.description,
                "category": tool.category,
                "status": tool.status,
                "capabilities": tool.capabilities,
                "priority": tool.priority,
                "stars": tool.stars,
                "language": tool.language,
                "local_path": tool.local_path,
                "api_endpoint": tool.api_endpoint
            }
        
        return status
    
    async def test_integrations(self) -> Dict[str, Any]:
        """Test all installed tool integrations"""
        results = {}
        
        for tool_name, tool in self.tools.items():
            if tool.status != "installed":
                continue
            
            try:
                if tool.integration_type == "api" and tool.api_endpoint:
                    # Test API endpoint
                    async with aiohttp.ClientSession() as session:
                        async with session.get(f"{tool.api_endpoint}/health") as response:
                            results[tool_name] = {
                                "status": "healthy" if response.status == 200 else "unhealthy",
                                "response_code": response.status,
                                "type": "api_test"
                            }
                elif tool.integration_type == "cli":
                    # Test CLI availability
                    process = await asyncio.create_subprocess_shell(
                        f"{tool_name.lower()} --version",
                        stdout=asyncio.subprocess.PIPE,
                        stderr=asyncio.subprocess.PIPE
                    )
                    stdout, stderr = await process.communicate()
                    
                    results[tool_name] = {
                        "status": "available" if process.returncode == 0 else "unavailable",
                        "version": stdout.decode().strip(),
                        "type": "cli_test"
                    }
                else:
                    results[tool_name] = {
                        "status": "installed",
                        "type": "library_installed"
                    }
                    
            except Exception as e:
                results[tool_name] = {
                    "status": "error",
                    "error": str(e),
                    "type": "test_failed"
                }
        
        return results
    
    def export_configuration(self, file_path: str):
        """Export tools configuration to JSON file"""
        config_data = {
            "tools": {name: asdict(tool) for name, tool in self.tools.items()},
            "base_install_path": str(self.base_install_path),
            "exported_at": datetime.now().isoformat()
        }
        
        with open(file_path, 'w') as f:
            json.dump(config_data, f, indent=2)
    
    def generate_installation_script(self, tool_names: List[str] = None) -> str:
        """Generate installation script for selected tools"""
        if tool_names is None:
            tool_names = [tool.name for tool in self.tools.values() if tool.priority == 1]
        
        script_lines = [
            "#!/bin/bash",
            "# Claude Code Ecosystem Hub - GitHub Tools Installation Script",
            f"# Generated on {datetime.now().isoformat()}",
            "",
            "echo 'Starting GitHub tools installation...'",
            ""
        ]
        
        for tool_name in tool_names:
            if tool_name in self.tools:
                tool = self.tools[tool_name]
                script_lines.extend([
                    f"echo 'Installing {tool.name}...'",
                    f"# {tool.description}",
                    f"{tool.installation_method}",
                    "if [ $? -eq 0 ]; then",
                    f"    echo '{tool.name} installed successfully'",
                    "else",
                    f"    echo 'Failed to install {tool.name}'",
                    "fi",
                    ""
                ])
        
        script_lines.append("echo 'Installation complete!'")
        return "\n".join(script_lines)

# Global instance for the ecosystem
github_tools = GitHubToolsIntegrator()

# Usage example
async def setup_ecosystem_tools():
    """Setup demonstration for ecosystem tools"""
    try:
        # Get integration status
        status = github_tools.get_integration_status()
        print(f"Integration status: {json.dumps(status, indent=2)}")
        
        # Install priority tools
        install_result = await github_tools.auto_install_priority_tools()
        print(f"Installation result: {json.dumps(install_result, indent=2)}")
        
        # Test integrations
        test_result = await github_tools.test_integrations()
        print(f"Integration tests: {json.dumps(test_result, indent=2)}")
        
        # Generate installation script
        script = github_tools.generate_installation_script()
        with open("install_tools.sh", "w") as f:
            f.write(script)
        print("Installation script generated: install_tools.sh")
        
    except Exception as e:
        logger.error(f"Setup failed: {e}")

if __name__ == "__main__":
    # Run demo
    asyncio.run(setup_ecosystem_tools())