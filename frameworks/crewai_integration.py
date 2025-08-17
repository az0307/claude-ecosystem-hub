"""
CrewAI Framework Integration for Claude Code Ecosystem Hub
Enhanced agent collaboration with role-based autonomous AI agents
"""

import asyncio
import json
import logging
import os
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)

# CrewAI imports (will be installed)
try:
    from crewai import Agent, Task, Crew, Process
    from crewai.tools import BaseTool
    CREWAI_AVAILABLE = True
except ImportError:
    CREWAI_AVAILABLE = False
    logger.warning("CrewAI not available. Install with: pip install crewai")

@dataclass
class AgentRole:
    name: str
    role: str
    goal: str
    backstory: str
    tools: List[str]
    max_iter: int = 10
    verbose: bool = True
    allow_delegation: bool = True
    max_execution_time: Optional[int] = None

@dataclass
class CrewTask:
    description: str
    agent_role: str
    expected_output: str
    tools: List[str] = None
    async_execution: bool = False
    context: Optional[List[str]] = None
    output_file: Optional[str] = None

@dataclass
class CrewConfiguration:
    name: str
    description: str
    agents: List[AgentRole]
    tasks: List[CrewTask]
    process: str = "sequential"  # sequential, hierarchical
    max_rpm: int = 10
    memory: bool = True
    verbose: bool = True
    output_log_file: Optional[str] = None

class EcosystemTools:
    """Custom tools for Claude Code Ecosystem Hub integration"""
    
    class DatabaseQueryTool(BaseTool):
        name: str = "database_query"
        description: str = "Query the ecosystem database for information"
        
        def _run(self, query: str) -> str:
            """Execute database query"""
            try:
                # Simulate database query
                return f"Database query result for: {query}"
            except Exception as e:
                return f"Database query failed: {e}"
    
    class APICallTool(BaseTool):
        name: str = "api_call"
        description: str = "Make API calls to external services"
        
        def _run(self, endpoint: str, method: str = "GET", data: str = None) -> str:
            """Make API call"""
            try:
                # Simulate API call
                return f"API call to {endpoint} with method {method} completed"
            except Exception as e:
                return f"API call failed: {e}"
    
    class FileOperationTool(BaseTool):
        name: str = "file_operation"
        description: str = "Perform file operations (read, write, modify)"
        
        def _run(self, operation: str, file_path: str, content: str = None) -> str:
            """Perform file operation"""
            try:
                if operation == "read":
                    if os.path.exists(file_path):
                        with open(file_path, 'r') as f:
                            return f.read()
                    return "File not found"
                elif operation == "write":
                    with open(file_path, 'w') as f:
                        f.write(content or "")
                    return f"File written: {file_path}"
                elif operation == "append":
                    with open(file_path, 'a') as f:
                        f.write(content or "")
                    return f"Content appended to: {file_path}"
                else:
                    return f"Unknown operation: {operation}"
            except Exception as e:
                return f"File operation failed: {e}"
    
    class MCPIntegrationTool(BaseTool):
        name: str = "mcp_integration"
        description: str = "Interact with MCP servers and integrations"
        
        def _run(self, server: str, action: str, parameters: str = None) -> str:
            """Interact with MCP server"""
            try:
                # Simulate MCP interaction
                return f"MCP server {server} executed action {action} with parameters {parameters}"
            except Exception as e:
                return f"MCP integration failed: {e}"
    
    class RevenueAnalysisTool(BaseTool):
        name: str = "revenue_analysis"
        description: str = "Analyze revenue data and generate insights"
        
        def _run(self, timeframe: str, metrics: str = "all") -> str:
            """Analyze revenue data"""
            try:
                # Simulate revenue analysis
                return f"Revenue analysis for {timeframe} with metrics {metrics}: Growth of 15% detected"
            except Exception as e:
                return f"Revenue analysis failed: {e}"

class CrewAIIntegrator:
    """CrewAI integration for enhanced agent collaboration"""
    
    def __init__(self, ecosystem_path: str):
        self.ecosystem_path = Path(ecosystem_path)
        self.crews: Dict[str, Any] = {}
        self.configurations: Dict[str, CrewConfiguration] = {}
        self.tools = EcosystemTools()
        
        # Initialize default crews
        self._init_default_crews()
        
        # Check CrewAI availability
        if not CREWAI_AVAILABLE:
            logger.error("CrewAI not available. Please install: pip install crewai")
            return
    
    def _init_default_crews(self):
        """Initialize default crew configurations"""
        
        # Business Analysis Crew
        self.configurations["business_analysis"] = CrewConfiguration(
            name="Business Analysis Crew",
            description="Comprehensive business analysis and optimization crew",
            agents=[
                AgentRole(
                    name="business_analyst",
                    role="Senior Business Analyst",
                    goal="Analyze business performance and identify optimization opportunities",
                    backstory="Expert business analyst with 10+ years experience in performance optimization and strategic planning",
                    tools=["database_query", "revenue_analysis", "api_call"]
                ),
                AgentRole(
                    name="data_scientist",
                    role="Data Science Specialist",
                    goal="Extract insights from data and create predictive models",
                    backstory="PhD in Data Science with expertise in machine learning and statistical analysis",
                    tools=["database_query", "api_call", "file_operation"]
                ),
                AgentRole(
                    name="strategy_consultant",
                    role="Strategic Consultant",
                    goal="Develop strategic recommendations based on analysis",
                    backstory="Former McKinsey consultant specializing in technology and AI strategy",
                    tools=["revenue_analysis", "file_operation"]
                )
            ],
            tasks=[
                CrewTask(
                    description="Analyze current business performance metrics and identify trends",
                    agent_role="business_analyst",
                    expected_output="Comprehensive business performance report with key metrics and trends"
                ),
                CrewTask(
                    description="Perform advanced statistical analysis on business data",
                    agent_role="data_scientist",
                    expected_output="Statistical analysis report with predictive insights and recommendations"
                ),
                CrewTask(
                    description="Synthesize analysis into strategic recommendations",
                    agent_role="strategy_consultant",
                    expected_output="Strategic action plan with prioritized recommendations and implementation timeline"
                )
            ],
            process="sequential"
        )
        
        # Technical Operations Crew
        self.configurations["technical_operations"] = CrewConfiguration(
            name="Technical Operations Crew",
            description="System monitoring, optimization, and maintenance crew",
            agents=[
                AgentRole(
                    name="devops_engineer",
                    role="Senior DevOps Engineer",
                    goal="Monitor and optimize system infrastructure and deployments",
                    backstory="Expert DevOps engineer with experience in large-scale system operations and automation",
                    tools=["api_call", "file_operation", "database_query"]
                ),
                AgentRole(
                    name="security_specialist",
                    role="Cybersecurity Specialist",
                    goal="Ensure system security and compliance",
                    backstory="Certified security professional with expertise in enterprise security and compliance",
                    tools=["api_call", "file_operation", "database_query"]
                ),
                AgentRole(
                    name="performance_engineer",
                    role="Performance Engineer",
                    goal="Optimize system performance and scalability",
                    backstory="Performance optimization expert with deep knowledge of distributed systems",
                    tools=["database_query", "api_call", "file_operation"]
                )
            ],
            tasks=[
                CrewTask(
                    description="Monitor system health and identify performance issues",
                    agent_role="devops_engineer",
                    expected_output="System health report with identified issues and recommended fixes"
                ),
                CrewTask(
                    description="Conduct security audit and compliance check",
                    agent_role="security_specialist",
                    expected_output="Security audit report with vulnerability assessment and remediation plan"
                ),
                CrewTask(
                    description="Analyze system performance and recommend optimizations",
                    agent_role="performance_engineer",
                    expected_output="Performance optimization plan with specific recommendations and expected improvements"
                )
            ],
            process="sequential"
        )
        
        # Customer Success Crew
        self.configurations["customer_success"] = CrewConfiguration(
            name="Customer Success Crew",
            description="Customer onboarding, support, and success management crew",
            agents=[
                AgentRole(
                    name="customer_success_manager",
                    role="Customer Success Manager",
                    goal="Ensure customer satisfaction and success with the platform",
                    backstory="Experienced customer success professional with expertise in SaaS platforms and AI tools",
                    tools=["database_query", "api_call", "file_operation"]
                ),
                AgentRole(
                    name="technical_support_specialist",
                    role="Technical Support Specialist",
                    goal="Provide technical assistance and troubleshooting",
                    backstory="Technical support expert with deep knowledge of AI systems and integrations",
                    tools=["database_query", "api_call", "file_operation", "mcp_integration"]
                ),
                AgentRole(
                    name="product_trainer",
                    role="Product Training Specialist",
                    goal="Educate customers on platform features and best practices",
                    backstory="Product training expert with experience in AI and automation platforms",
                    tools=["file_operation", "api_call"]
                )
            ],
            tasks=[
                CrewTask(
                    description="Analyze customer usage patterns and identify success opportunities",
                    agent_role="customer_success_manager",
                    expected_output="Customer success analysis with usage insights and engagement recommendations"
                ),
                CrewTask(
                    description="Review technical support tickets and identify common issues",
                    agent_role="technical_support_specialist",
                    expected_output="Technical support analysis with common issues and resolution improvements"
                ),
                CrewTask(
                    description="Develop training materials and best practice guides",
                    agent_role="product_trainer",
                    expected_output="Comprehensive training materials and best practice documentation"
                )
            ],
            process="sequential"
        )
        
        # Marketing and Growth Crew
        self.configurations["marketing_growth"] = CrewConfiguration(
            name="Marketing and Growth Crew",
            description="Marketing strategy, content creation, and growth optimization crew",
            agents=[
                AgentRole(
                    name="marketing_strategist",
                    role="Digital Marketing Strategist",
                    goal="Develop and execute comprehensive marketing strategies",
                    backstory="Senior marketing professional with expertise in B2B SaaS and AI technology marketing",
                    tools=["api_call", "database_query", "file_operation"]
                ),
                AgentRole(
                    name="content_creator",
                    role="Technical Content Creator",
                    goal="Create engaging technical content and documentation",
                    backstory="Technical writer and content creator with expertise in AI and software development",
                    tools=["file_operation", "api_call"]
                ),
                AgentRole(
                    name="growth_hacker",
                    role="Growth Hacker",
                    goal="Identify and implement growth opportunities",
                    backstory="Growth hacking expert with experience in scaling SaaS platforms and technical products",
                    tools=["database_query", "api_call", "revenue_analysis"]
                )
            ],
            tasks=[
                CrewTask(
                    description="Analyze market trends and develop marketing strategy",
                    agent_role="marketing_strategist",
                    expected_output="Comprehensive marketing strategy with channel recommendations and campaign plans"
                ),
                CrewTask(
                    description="Create technical content and documentation for target audience",
                    agent_role="content_creator",
                    expected_output="High-quality technical content including blog posts, tutorials, and documentation"
                ),
                CrewTask(
                    description="Identify growth opportunities and optimization strategies",
                    agent_role="growth_hacker",
                    expected_output="Growth optimization plan with specific tactics and expected impact"
                )
            ],
            process="sequential"
        )
    
    async def create_crew(self, config_name: str) -> Optional[Any]:
        """Create and initialize a CrewAI crew"""
        if not CREWAI_AVAILABLE:
            logger.error("CrewAI not available")
            return None
        
        if config_name not in self.configurations:
            logger.error(f"Configuration {config_name} not found")
            return None
        
        config = self.configurations[config_name]
        
        try:
            # Create agents
            agents = []
            for agent_config in config.agents:
                # Get tools for this agent
                agent_tools = self._get_tools_for_agent(agent_config.tools)
                
                agent = Agent(
                    role=agent_config.role,
                    goal=agent_config.goal,
                    backstory=agent_config.backstory,
                    tools=agent_tools,
                    verbose=agent_config.verbose,
                    allow_delegation=agent_config.allow_delegation,
                    max_iter=agent_config.max_iter,
                    max_execution_time=agent_config.max_execution_time
                )
                agents.append(agent)
            
            # Create tasks
            tasks = []
            for task_config in config.tasks:
                # Find the agent for this task
                agent = None
                for i, agent_config in enumerate(config.agents):
                    if agent_config.name == task_config.agent_role:
                        agent = agents[i]
                        break
                
                if not agent:
                    logger.error(f"Agent {task_config.agent_role} not found for task")
                    continue
                
                task = Task(
                    description=task_config.description,
                    agent=agent,
                    expected_output=task_config.expected_output,
                    tools=self._get_tools_for_agent(task_config.tools) if task_config.tools else None,
                    async_execution=task_config.async_execution,
                    context=task_config.context,
                    output_file=task_config.output_file
                )
                tasks.append(task)
            
            # Create crew
            process_type = Process.sequential if config.process == "sequential" else Process.hierarchical
            
            crew = Crew(
                agents=agents,
                tasks=tasks,
                process=process_type,
                max_rpm=config.max_rpm,
                memory=config.memory,
                verbose=config.verbose,
                output_log_file=config.output_log_file
            )
            
            self.crews[config_name] = crew
            logger.info(f"Created crew: {config.name}")
            return crew
            
        except Exception as e:
            logger.error(f"Failed to create crew {config_name}: {e}")
            return None
    
    def _get_tools_for_agent(self, tool_names: List[str]) -> List[Any]:
        """Get tool instances for agent"""
        if not tool_names:
            return []
        
        available_tools = {
            "database_query": self.tools.DatabaseQueryTool(),
            "api_call": self.tools.APICallTool(),
            "file_operation": self.tools.FileOperationTool(),
            "mcp_integration": self.tools.MCPIntegrationTool(),
            "revenue_analysis": self.tools.RevenueAnalysisTool()
        }
        
        return [available_tools[tool] for tool in tool_names if tool in available_tools]
    
    async def execute_crew(self, config_name: str, inputs: Dict[str, Any] = None) -> Dict[str, Any]:
        """Execute a crew with given inputs"""
        if not CREWAI_AVAILABLE:
            return {"success": False, "error": "CrewAI not available"}
        
        if config_name not in self.crews:
            crew = await self.create_crew(config_name)
            if not crew:
                return {"success": False, "error": f"Failed to create crew {config_name}"}
        
        crew = self.crews[config_name]
        
        try:
            logger.info(f"Executing crew: {config_name}")
            start_time = datetime.now()
            
            # Execute the crew
            result = crew.kickoff(inputs=inputs or {})
            
            end_time = datetime.now()
            execution_time = (end_time - start_time).total_seconds()
            
            # Log execution
            await self._log_crew_execution(config_name, execution_time, True, str(result))
            
            return {
                "success": True,
                "crew_name": config_name,
                "execution_time": execution_time,
                "result": str(result),
                "timestamp": end_time.isoformat()
            }
            
        except Exception as e:
            logger.error(f"Crew execution failed for {config_name}: {e}")
            await self._log_crew_execution(config_name, 0, False, str(e))
            
            return {
                "success": False,
                "crew_name": config_name,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def _log_crew_execution(self, crew_name: str, execution_time: float, 
                                 success: bool, result: str):
        """Log crew execution to file"""
        log_dir = self.ecosystem_path / "logs" / "crewai"
        log_dir.mkdir(parents=True, exist_ok=True)
        
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "crew_name": crew_name,
            "execution_time": execution_time,
            "success": success,
            "result": result[:1000] if len(result) > 1000 else result  # Truncate long results
        }
        
        log_file = log_dir / f"crew_executions_{datetime.now().strftime('%Y-%m-%d')}.jsonl"
        with open(log_file, 'a') as f:
            f.write(json.dumps(log_entry) + "\n")
    
    async def get_crew_status(self) -> Dict[str, Any]:
        """Get status of all crews"""
        status = {
            "crewai_available": CREWAI_AVAILABLE,
            "configured_crews": len(self.configurations),
            "active_crews": len(self.crews),
            "crews": {}
        }
        
        for config_name, config in self.configurations.items():
            status["crews"][config_name] = {
                "name": config.name,
                "description": config.description,
                "agents_count": len(config.agents),
                "tasks_count": len(config.tasks),
                "process": config.process,
                "active": config_name in self.crews
            }
        
        return status
    
    async def execute_business_analysis(self, timeframe: str = "30d") -> Dict[str, Any]:
        """Execute business analysis crew with specific timeframe"""
        inputs = {
            "timeframe": timeframe,
            "analysis_date": datetime.now().isoformat()
        }
        
        return await self.execute_crew("business_analysis", inputs)
    
    async def execute_technical_operations(self, focus_area: str = "all") -> Dict[str, Any]:
        """Execute technical operations crew with specific focus"""
        inputs = {
            "focus_area": focus_area,
            "analysis_date": datetime.now().isoformat()
        }
        
        return await self.execute_crew("technical_operations", inputs)
    
    async def execute_customer_success_analysis(self, customer_segment: str = "all") -> Dict[str, Any]:
        """Execute customer success crew for specific segment"""
        inputs = {
            "customer_segment": customer_segment,
            "analysis_date": datetime.now().isoformat()
        }
        
        return await self.execute_crew("customer_success", inputs)
    
    async def execute_marketing_growth_analysis(self, campaign_focus: str = "general") -> Dict[str, Any]:
        """Execute marketing and growth crew with specific focus"""
        inputs = {
            "campaign_focus": campaign_focus,
            "analysis_date": datetime.now().isoformat()
        }
        
        return await self.execute_crew("marketing_growth", inputs)
    
    def add_custom_crew(self, config: CrewConfiguration):
        """Add custom crew configuration"""
        self.configurations[config.name.lower().replace(" ", "_")] = config
        logger.info(f"Added custom crew configuration: {config.name}")
    
    def get_crew_configurations(self) -> Dict[str, CrewConfiguration]:
        """Get all crew configurations"""
        return self.configurations.copy()
    
    async def run_parallel_analysis(self, crews: List[str] = None) -> Dict[str, Any]:
        """Run multiple crews in parallel"""
        if not crews:
            crews = ["business_analysis", "technical_operations", "customer_success", "marketing_growth"]
        
        logger.info(f"Running parallel analysis with crews: {crews}")
        
        # Create tasks for each crew
        tasks = []
        for crew_name in crews:
            if crew_name in self.configurations:
                tasks.append(self.execute_crew(crew_name))
        
        # Execute all crews in parallel
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Compile results
        parallel_results = {
            "execution_timestamp": datetime.now().isoformat(),
            "crews_executed": len(tasks),
            "results": {}
        }
        
        for i, result in enumerate(results):
            crew_name = crews[i] if i < len(crews) else f"crew_{i}"
            if isinstance(result, Exception):
                parallel_results["results"][crew_name] = {
                    "success": False,
                    "error": str(result)
                }
            else:
                parallel_results["results"][crew_name] = result
        
        # Save comprehensive analysis
        await self._save_parallel_analysis(parallel_results)
        
        return parallel_results
    
    async def _save_parallel_analysis(self, results: Dict[str, Any]):
        """Save parallel analysis results"""
        analysis_dir = self.ecosystem_path / "analysis" / "crewai"
        analysis_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        results_file = analysis_dir / f"parallel_analysis_{timestamp}.json"
        
        with open(results_file, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        logger.info(f"Parallel analysis results saved to: {results_file}")

# Global instance for the ecosystem
crewai_integrator = CrewAIIntegrator("C:\\Users\\User\\Desktop\\my claude code\\claude-ecosystem-hub")

# Usage example and integration helpers
async def demo_crewai_integration():
    """Demonstration of CrewAI integration"""
    try:
        if not CREWAI_AVAILABLE:
            print("CrewAI not available. Please install: pip install crewai")
            return
        
        # Get crew status
        status = await crewai_integrator.get_crew_status()
        print(f"CrewAI Status: {json.dumps(status, indent=2)}")
        
        # Execute business analysis crew
        print("\nExecuting Business Analysis Crew...")
        business_result = await crewai_integrator.execute_business_analysis("30d")
        print(f"Business Analysis Result: {business_result}")
        
        # Execute technical operations crew
        print("\nExecuting Technical Operations Crew...")
        tech_result = await crewai_integrator.execute_technical_operations("performance")
        print(f"Technical Operations Result: {tech_result}")
        
        # Run parallel analysis
        print("\nRunning Parallel Analysis...")
        parallel_result = await crewai_integrator.run_parallel_analysis(
            ["business_analysis", "technical_operations"]
        )
        print(f"Parallel Analysis completed with {len(parallel_result['results'])} crews")
        
    except Exception as e:
        logger.error(f"Demo failed: {e}")

if __name__ == "__main__":
    # Run demo
    asyncio.run(demo_crewai_integration())