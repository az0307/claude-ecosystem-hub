"""
AutoBoros.ai - Advanced AI Agent Orchestrator
Production-ready orchestration system with dynamic agent management and workflow execution
"""

import asyncio
import json
import logging
import uuid
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
import yaml

logger = logging.getLogger(__name__)

class AgentRole(Enum):
    MAIN = "main"
    SUBAGENT = "subagent"
    ORCHESTRATOR = "orchestrator"
    SUPERVISOR = "supervisor"

class WorkflowStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

@dataclass
class AgentCapability:
    name: str
    description: str
    input_types: List[str]
    output_types: List[str]
    complexity_score: float = 1.0
    resource_requirements: Dict[str, Any] = field(default_factory=dict)
    
@dataclass
class Task:
    id: str
    name: str
    description: str
    agent_id: str
    type: str = "general"
    priority: int = 5
    dependencies: List[str] = field(default_factory=list)
    context: Dict[str, Any] = field(default_factory=dict)
    constraints: Dict[str, Any] = field(default_factory=dict)
    expected_output: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    execution_time: Optional[float] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

@dataclass
class Workflow:
    id: str
    name: str
    description: str
    template_name: Optional[str] = None
    tasks: List[Task] = field(default_factory=list)
    status: WorkflowStatus = WorkflowStatus.PENDING
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    context: Dict[str, Any] = field(default_factory=dict)
    execution_plan: Dict[str, Any] = field(default_factory=dict)
    results: Dict[str, Any] = field(default_factory=dict)

@dataclass
class AgentInstance:
    id: str
    name: str
    role: AgentRole
    department: str
    capabilities: List[AgentCapability]
    parent_agent: Optional[str] = None
    subagents: List[str] = field(default_factory=list)
    status: str = "inactive"
    current_task: Optional[str] = None
    performance_metrics: Dict[str, Any] = field(default_factory=dict)
    config: Dict[str, Any] = field(default_factory=dict)
    last_activity: datetime = field(default_factory=datetime.utcnow)
    system_prompt: str = ""
    personality_traits: List[str] = field(default_factory=list)
    collaboration_style: str = "Standard"
    output_format: str = "JSON"

class AutoBorosOrchestrator:
    """
    Advanced AI Agent Orchestrator for AutoBoros.ai
    
    Features:
    - Dynamic agent registration and discovery
    - Hierarchical agent management with subagent spawning
    - Workflow templates and execution
    - Load balancing and performance monitoring
    - Real-time status tracking and metrics
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        
        # Core collections
        self.agents: Dict[str, AgentInstance] = {}
        self.workflows: Dict[str, Workflow] = {}
        self.active_tasks: Dict[str, Task] = {}
        
        # Agent management
        self.capability_index: Dict[str, List[str]] = {}
        self.agent_hierarchy: Dict[str, List[str]] = {}
        
        # System components
        self.message_bus = None
        self.context_store = None
        self.performance_monitor = PerformanceMonitor()
        self.load_balancer = LoadBalancer()
        
        # Workflow templates
        self.workflow_templates = self._initialize_workflow_templates()
        
        # System state
        self.is_running = False
        self.startup_time = datetime.utcnow()
        
    def _initialize_workflow_templates(self) -> Dict[str, Dict[str, Any]]:
        """Initialize predefined workflow templates"""
        return {
            "content_creation": {
                "name": "Content Creation Workflow",
                "description": "End-to-end content creation and distribution",
                "phases": [
                    {
                        "name": "research",
                        "description": "Market research and trend analysis",
                        "agents": ["trend-researcher", "audience-analyst"],
                        "parallel": True,
                        "outputs": ["trend_report", "audience_insights"]
                    },
                    {
                        "name": "planning",
                        "description": "Content strategy and calendar planning",
                        "agents": ["content-strategist", "brand-guardian"],
                        "parallel": True,
                        "dependencies": ["research"],
                        "outputs": ["content_calendar", "brand_guidelines"]
                    },
                    {
                        "name": "creation",
                        "description": "Content generation and asset creation",
                        "agents": ["content-creator", "visual-designer", "copywriter"],
                        "parallel": True,
                        "dependencies": ["planning"],
                        "outputs": ["written_content", "visual_assets", "copy_variations"]
                    },
                    {
                        "name": "optimization",
                        "description": "SEO and platform optimization",
                        "agents": ["seo-optimizer", "social-media-specialist"],
                        "parallel": True,
                        "dependencies": ["creation"],
                        "outputs": ["optimized_content", "platform_variants"]
                    },
                    {
                        "name": "distribution",
                        "description": "Multi-platform content distribution",
                        "agents": ["distribution-manager", "analytics-tracker"],
                        "parallel": False,
                        "dependencies": ["optimization"],
                        "outputs": ["published_content", "performance_baseline"]
                    }
                ]
            },
            
            "business_formation": {
                "name": "Business Formation Workflow",
                "description": "Complete business entity setup and compliance",
                "phases": [
                    {
                        "name": "planning",
                        "description": "Business structure planning and strategy",
                        "agents": ["business-strategist", "legal-advisor"],
                        "parallel": True,
                        "outputs": ["business_plan", "legal_structure"]
                    },
                    {
                        "name": "registration",
                        "description": "Entity registration and licensing",
                        "agents": ["registration-specialist", "compliance-officer"],
                        "parallel": False,
                        "dependencies": ["planning"],
                        "outputs": ["entity_registration", "licenses"]
                    },
                    {
                        "name": "financial_setup",
                        "description": "Banking and financial system setup",
                        "agents": ["financial-advisor", "tax-specialist"],
                        "parallel": True,
                        "dependencies": ["registration"],
                        "outputs": ["banking_setup", "tax_registration"]
                    },
                    {
                        "name": "compliance",
                        "description": "Ongoing compliance monitoring setup",
                        "agents": ["compliance-monitor", "audit-specialist"],
                        "parallel": True,
                        "dependencies": ["financial_setup"],
                        "outputs": ["compliance_calendar", "audit_framework"]
                    }
                ]
            },
            
            "system_development": {
                "name": "System Development Workflow",
                "description": "Full-stack system development and deployment",
                "phases": [
                    {
                        "name": "architecture",
                        "description": "System architecture and design",
                        "agents": ["system-architect", "database-designer"],
                        "parallel": True,
                        "outputs": ["system_architecture", "database_schema"]
                    },
                    {
                        "name": "backend_development",
                        "description": "Backend API and services development",
                        "agents": ["backend-developer", "api-specialist"],
                        "parallel": True,
                        "dependencies": ["architecture"],
                        "outputs": ["backend_services", "api_documentation"]
                    },
                    {
                        "name": "frontend_development",
                        "description": "Frontend interface development",
                        "agents": ["frontend-developer", "ui-designer"],
                        "parallel": True,
                        "dependencies": ["architecture"],
                        "outputs": ["frontend_application", "ui_components"]
                    },
                    {
                        "name": "integration_testing",
                        "description": "System integration and testing",
                        "agents": ["test-engineer", "qa-specialist"],
                        "parallel": False,
                        "dependencies": ["backend_development", "frontend_development"],
                        "outputs": ["test_results", "quality_report"]
                    },
                    {
                        "name": "deployment",
                        "description": "Production deployment and monitoring",
                        "agents": ["devops-engineer", "monitoring-specialist"],
                        "parallel": False,
                        "dependencies": ["integration_testing"],
                        "outputs": ["deployment_success", "monitoring_setup"]
                    }
                ]
            },
            
            "campaign_automation": {
                "name": "Marketing Campaign Automation",
                "description": "Automated marketing campaign execution",
                "phases": [
                    {
                        "name": "campaign_design",
                        "description": "Campaign strategy and design",
                        "agents": ["campaign-strategist", "creative-director"],
                        "parallel": True,
                        "outputs": ["campaign_strategy", "creative_brief"]
                    },
                    {
                        "name": "asset_creation",
                        "description": "Marketing asset creation",
                        "agents": ["graphic-designer", "copywriter", "video-editor"],
                        "parallel": True,
                        "dependencies": ["campaign_design"],
                        "outputs": ["visual_assets", "copy_assets", "video_content"]
                    },
                    {
                        "name": "automation_setup",
                        "description": "Campaign automation configuration",
                        "agents": ["automation-specialist", "email-marketer"],
                        "parallel": True,
                        "dependencies": ["asset_creation"],
                        "outputs": ["automation_workflows", "email_sequences"]
                    },
                    {
                        "name": "launch_execution",
                        "description": "Campaign launch and monitoring",
                        "agents": ["campaign-manager", "analytics-specialist"],
                        "parallel": False,
                        "dependencies": ["automation_setup"],
                        "outputs": ["campaign_launch", "performance_tracking"]
                    }
                ]
            }
        }
    
    async def initialize(self, message_bus=None, context_store=None):
        """Initialize the orchestrator with external dependencies"""
        self.message_bus = message_bus
        self.context_store = context_store
        self.is_running = True
        
        logger.info("AutoBoros Orchestrator initialized successfully")
        
    async def register_agent(self, agent_config: Dict[str, Any]) -> str:
        """Register a new agent with the orchestrator"""
        agent_id = agent_config.get("id") or str(uuid.uuid4())
        
        # Create agent capabilities
        capabilities = []
        for cap_config in agent_config.get("capabilities", []):
            if isinstance(cap_config, str):
                # Simple capability name
                capability = AgentCapability(
                    name=cap_config,
                    description=f"{cap_config} capability",
                    input_types=["text", "json"],
                    output_types=["text", "json"]
                )
            else:
                # Detailed capability configuration
                capability = AgentCapability(
                    name=cap_config["name"],
                    description=cap_config.get("description", ""),
                    input_types=cap_config.get("input_types", ["text"]),
                    output_types=cap_config.get("output_types", ["text"]),
                    complexity_score=cap_config.get("complexity_score", 1.0),
                    resource_requirements=cap_config.get("resource_requirements", {})
                )
            capabilities.append(capability)
        
        # Create agent instance
        agent = AgentInstance(
            id=agent_id,
            name=agent_config["name"],
            role=AgentRole(agent_config.get("role", "main")),
            department=agent_config.get("department", "general"),
            capabilities=capabilities,
            parent_agent=agent_config.get("parent_agent"),
            config=agent_config,
            system_prompt=agent_config.get("system_prompt", ""),
            personality_traits=agent_config.get("personality_traits", []),
            collaboration_style=agent_config.get("collaboration_style", "Standard"),
            output_format=agent_config.get("output_format", "JSON"),
            status="active"
        )
        
        # Register agent
        self.agents[agent_id] = agent
        
        # Update capability index
        for capability in capabilities:
            if capability.name not in self.capability_index:
                self.capability_index[capability.name] = []
            self.capability_index[capability.name].append(agent_id)
        
        # Handle parent-child relationships
        if agent.parent_agent and agent.parent_agent in self.agents:
            self.agents[agent.parent_agent].subagents.append(agent_id)
            if agent.parent_agent not in self.agent_hierarchy:
                self.agent_hierarchy[agent.parent_agent] = []
            self.agent_hierarchy[agent.parent_agent].append(agent_id)
        
        logger.info(f"Registered agent: {agent.name} ({agent_id}) with role: {agent.role.value}")
        return agent_id
    
    async def create_workflow_from_template(self, template_name: str, description: str, config: Dict[str, Any] = None) -> str:
        """Create a workflow from a predefined template"""
        if template_name not in self.workflow_templates:
            raise ValueError(f"Template '{template_name}' not found")
        
        template = self.workflow_templates[template_name]
        workflow_id = str(uuid.uuid4())
        config = config or {}
        
        workflow = Workflow(
            id=workflow_id,
            name=f"{template['name']} - {datetime.utcnow().strftime('%Y%m%d_%H%M%S')}",
            description=description,
            template_name=template_name,
            metadata={
                "template": template_name,
                "original_description": description,
                "config": config
            }
        )
        
        # Create tasks from template phases
        previous_phase_tasks = {}
        
        for phase in template["phases"]:
            phase_tasks = []
            
            for agent_name in phase["agents"]:
                # Find agent by name or capability
                agent_id = await self._find_agent_by_name_or_capability(agent_name)
                if not agent_id:
                    logger.warning(f"Agent '{agent_name}' not found for workflow {workflow_id}")
                    continue
                
                task_id = str(uuid.uuid4())
                task = Task(
                    id=task_id,
                    name=f"{phase['name']}_{agent_name}",
                    description=f"Execute {phase['description']} using {agent_name}",
                    agent_id=agent_id,
                    type=phase["name"],
                    metadata={
                        "phase": phase["name"],
                        "template": template_name,
                        "parallel": phase.get("parallel", False),
                        "agent_name": agent_name
                    }
                )
                
                # Add dependencies from previous phases
                if "dependencies" in phase:
                    for dep_phase in phase["dependencies"]:
                        if dep_phase in previous_phase_tasks:
                            task.dependencies.extend(previous_phase_tasks[dep_phase])
                
                workflow.tasks.append(task)
                phase_tasks.append(task_id)
            
            previous_phase_tasks[phase["name"]] = phase_tasks
        
        self.workflows[workflow_id] = workflow
        logger.info(f"Created workflow '{workflow.name}' from template '{template_name}' with {len(workflow.tasks)} tasks")
        return workflow_id
    
    async def execute_workflow(self, workflow_id: str) -> Dict[str, Any]:
        """Execute a workflow with comprehensive orchestration"""
        if workflow_id not in self.workflows:
            raise ValueError(f"Workflow '{workflow_id}' not found")
        
        workflow = self.workflows[workflow_id]
        workflow.status = WorkflowStatus.RUNNING
        workflow.started_at = datetime.utcnow()
        
        try:
            # Create execution plan
            execution_plan = await self._create_execution_plan(workflow)
            workflow.execution_plan = execution_plan
            
            # Execute workflow phases
            phase_results = {}
            for phase in execution_plan["phases"]:
                logger.info(f"Executing phase: {phase['name']} for workflow {workflow_id}")
                
                phase_result = await self._execute_phase(workflow, phase)
                phase_results[phase["name"]] = phase_result
                
                # Check for phase failures
                failed_tasks = [t for t in phase_result.values() if t.get("status") == "failed"]
                if failed_tasks and not phase.get("continue_on_failure", False):
                    raise Exception(f"Phase {phase['name']} failed with {len(failed_tasks)} failed tasks")
            
            workflow.status = WorkflowStatus.COMPLETED
            workflow.completed_at = datetime.utcnow()
            workflow.results = phase_results
            
            # Update performance metrics
            execution_time = (workflow.completed_at - workflow.started_at).total_seconds()
            await self.performance_monitor.record_workflow_completion(workflow, True, execution_time)
            
            return {
                "workflow_id": workflow_id,
                "status": "completed",
                "execution_time": execution_time,
                "phase_results": phase_results,
                "summary": await self._generate_workflow_summary(workflow)
            }
            
        except Exception as e:
            workflow.status = WorkflowStatus.FAILED
            workflow.completed_at = datetime.utcnow()
            
            execution_time = (workflow.completed_at - workflow.started_at).total_seconds() if workflow.started_at else 0
            await self.performance_monitor.record_workflow_completion(workflow, False, execution_time)
            
            logger.error(f"Workflow {workflow_id} failed: {e}")
            return {
                "workflow_id": workflow_id,
                "status": "failed",
                "error": str(e),
                "partial_results": workflow.results,
                "execution_time": execution_time
            }
    
    async def spawn_subagent(self, parent_agent_id: str, task_type: str, context: Dict[str, Any] = None) -> str:
        """Dynamically spawn a specialized subagent"""
        if parent_agent_id not in self.agents:
            raise ValueError(f"Parent agent '{parent_agent_id}' not found")
        
        parent_agent = self.agents[parent_agent_id]
        context = context or {}
        
        # Generate subagent configuration
        subagent_config = {
            "id": str(uuid.uuid4()),
            "name": f"{parent_agent.name}-{task_type}-subagent",
            "role": "subagent",
            "parent_agent": parent_agent_id,
            "department": parent_agent.department,
            "capabilities": [task_type],
            "system_prompt": f"""You are a specialized {task_type} subagent working under {parent_agent.name}.
            
            Your role is to provide focused, high-quality output for {task_type} tasks.
            
            Parent agent context: {parent_agent.config.get('description', '')}
            Task context: {context}
            
            Always provide detailed, actionable results that align with the parent agent's objectives.""",
            "personality_traits": ["focused", "specialized", "efficient"],
            "collaboration_style": "Direct reporting to parent agent",
            "output_format": "Structured JSON with detailed analysis"
        }
        
        # Register the subagent
        subagent_id = await self.register_agent(subagent_config)
        
        logger.info(f"Spawned {task_type} subagent '{subagent_id}' for parent '{parent_agent_id}'")
        return subagent_id
    
    async def get_status(self) -> Dict[str, Any]:
        """Get comprehensive orchestrator status"""
        active_workflows = len([w for w in self.workflows.values() if w.status == WorkflowStatus.RUNNING])
        completed_workflows = len([w for w in self.workflows.values() if w.status == WorkflowStatus.COMPLETED])
        failed_workflows = len([w for w in self.workflows.values() if w.status == WorkflowStatus.FAILED])
        
        total_agents = len(self.agents)
        active_agents = len([a for a in self.agents.values() if a.status == "active"])
        busy_agents = len([a for a in self.agents.values() if a.status == "busy"])
        
        uptime = datetime.utcnow() - self.startup_time
        
        return {
            "orchestrator": {
                "status": "running" if self.is_running else "stopped",
                "uptime_seconds": uptime.total_seconds(),
                "total_agents": total_agents,
                "active_agents": active_agents,
                "busy_agents": busy_agents,
                "total_workflows": len(self.workflows),
                "active_workflows": active_workflows,
                "completed_workflows": completed_workflows,
                "failed_workflows": failed_workflows,
                "capability_types": len(self.capability_index),
                "workflow_templates": len(self.workflow_templates)
            },
            "agents": {
                agent_id: {
                    "name": agent.name,
                    "role": agent.role.value,
                    "department": agent.department,
                    "status": agent.status,
                    "current_task": agent.current_task,
                    "capabilities": [cap.name for cap in agent.capabilities],
                    "subagents": len(agent.subagents),
                    "last_activity": agent.last_activity.isoformat()
                }
                for agent_id, agent in self.agents.items()
            },
            "workflows": {
                workflow_id: {
                    "name": workflow.name,
                    "status": workflow.status.value,
                    "template": workflow.template_name,
                    "tasks": len(workflow.tasks),
                    "progress": self._calculate_workflow_progress(workflow),
                    "created_at": workflow.created_at.isoformat(),
                    "execution_time": (
                        (workflow.completed_at - workflow.started_at).total_seconds()
                        if workflow.completed_at and workflow.started_at else None
                    )
                }
                for workflow_id, workflow in self.workflows.items()
            },
            "performance": await self.performance_monitor.get_summary()
        }
    
    # Private helper methods
    
    async def _find_agent_by_name_or_capability(self, identifier: str) -> Optional[str]:
        """Find agent by name or capability"""
        # First try exact name match
        for agent_id, agent in self.agents.items():
            if agent.name == identifier or agent.name.replace("-", "_") == identifier:
                return agent_id
        
        # Then try capability match
        if identifier in self.capability_index:
            available_agents = [
                agent_id for agent_id in self.capability_index[identifier]
                if self.agents[agent_id].status == "active"
            ]
            if available_agents:
                return self.load_balancer.select_best_agent(available_agents, self.agents)
        
        return None
    
    async def _create_execution_plan(self, workflow: Workflow) -> Dict[str, Any]:
        """Create optimized execution plan for workflow"""
        if not workflow.template_name or workflow.template_name not in self.workflow_templates:
            # Create simple sequential plan for custom workflows
            return {
                "strategy": "sequential",
                "phases": [
                    {
                        "name": "execution",
                        "task_ids": [task.id for task in workflow.tasks],
                        "parallel": False
                    }
                ]
            }
        
        template = self.workflow_templates[workflow.template_name]
        phases = []
        
        for phase_config in template["phases"]:
            # Find tasks for this phase
            phase_tasks = [
                task for task in workflow.tasks
                if task.metadata.get("phase") == phase_config["name"]
            ]
            
            if phase_tasks:
                phases.append({
                    "name": phase_config["name"],
                    "description": phase_config.get("description", ""),
                    "task_ids": [task.id for task in phase_tasks],
                    "parallel": phase_config.get("parallel", False),
                    "continue_on_failure": phase_config.get("continue_on_failure", False)
                })
        
        return {
            "strategy": "template_based",
            "template": workflow.template_name,
            "phases": phases,
            "estimated_duration": len(phases) * 30  # Rough estimate
        }
    
    async def _execute_phase(self, workflow: Workflow, phase: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a single workflow phase"""
        phase_tasks = [
            task for task in workflow.tasks
            if task.id in phase["task_ids"]
        ]
        
        if phase.get("parallel", False):
            # Execute tasks in parallel
            return await self._execute_tasks_parallel(phase_tasks)
        else:
            # Execute tasks sequentially
            return await self._execute_tasks_sequential(phase_tasks)
    
    async def _execute_tasks_parallel(self, tasks: List[Task]) -> Dict[str, Any]:
        """Execute multiple tasks in parallel"""
        async def execute_single_task(task):
            return await self._execute_task(task)
        
        # Execute all tasks concurrently
        results = await asyncio.gather(*[execute_single_task(task) for task in tasks], return_exceptions=True)
        
        # Process results
        phase_results = {}
        for task, result in zip(tasks, results):
            if isinstance(result, Exception):
                task.status = TaskStatus.FAILED
                task.error = str(result)
                phase_results[task.id] = {"status": "failed", "error": str(result)}
            else:
                task.status = TaskStatus.COMPLETED
                task.result = result
                phase_results[task.id] = result
        
        return phase_results
    
    async def _execute_tasks_sequential(self, tasks: List[Task]) -> Dict[str, Any]:
        """Execute tasks in sequence"""
        results = {}
        
        for task in tasks:
            try:
                result = await self._execute_task(task)
                task.status = TaskStatus.COMPLETED
                task.result = result
                results[task.id] = result
            except Exception as e:
                task.status = TaskStatus.FAILED
                task.error = str(e)
                results[task.id] = {"status": "failed", "error": str(e)}
                logger.error(f"Task {task.id} failed: {e}")
                break  # Stop sequential execution on failure
        
        return results
    
    async def _execute_task(self, task: Task) -> Dict[str, Any]:
        """Execute a single task"""
        task.status = TaskStatus.RUNNING
        task.started_at = datetime.utcnow()
        
        # Get the agent for this task
        agent = self.agents.get(task.agent_id)
        if not agent:
            raise ValueError(f"Agent {task.agent_id} not found")
        
        # Mark agent as busy
        agent.status = "busy"
        agent.current_task = task.id
        
        try:
            # Simulate task execution (in production, this would call the actual agent)
            await asyncio.sleep(0.1)  # Simulate processing time
            
            # Generate result based on task and agent capabilities
            result = await self._generate_task_result(task, agent)
            
            task.completed_at = datetime.utcnow()
            task.execution_time = (task.completed_at - task.started_at).total_seconds()
            
            # Update agent performance metrics
            await self.performance_monitor.record_task_completion(task, agent.id, True)
            
            return result
            
        except Exception as e:
            task.status = TaskStatus.FAILED
            task.error = str(e)
            task.completed_at = datetime.utcnow()
            
            # Update agent performance metrics
            await self.performance_monitor.record_task_completion(task, agent.id, False)
            
            raise
        finally:
            # Mark agent as available
            agent.status = "active"
            agent.current_task = None
            agent.last_activity = datetime.utcnow()
    
    async def _generate_task_result(self, task: Task, agent: AgentInstance) -> Dict[str, Any]:
        """Generate a comprehensive task result"""
        capability_names = [cap.name for cap in agent.capabilities]
        
        return {
            "task_id": task.id,
            "task_name": task.name,
            "task_type": task.type,
            "agent_id": agent.id,
            "agent_name": agent.name,
            "agent_role": agent.role.value,
            "capabilities_used": capability_names,
            "status": "completed",
            "output": f"Successfully completed {task.name} using {', '.join(capability_names)}",
            "deliverables": [
                {
                    "name": f"{task.type}_output",
                    "type": "document",
                    "content": f"Generated content for: {task.description}",
                    "format": agent.output_format,
                    "metadata": {
                        "agent": agent.name,
                        "timestamp": datetime.utcnow().isoformat(),
                        "complexity": sum(cap.complexity_score for cap in agent.capabilities) / len(agent.capabilities)
                    }
                }
            ],
            "metadata": {
                "execution_time": task.execution_time,
                "agent_department": agent.department,
                "task_context": task.context,
                "timestamp": datetime.utcnow().isoformat()
            },
            "recommendations": [
                f"Consider {agent.collaboration_style.lower()} for follow-up tasks",
                f"Results formatted as {agent.output_format} for downstream processing"
            ]
        }
    
    async def _generate_workflow_summary(self, workflow: Workflow) -> str:
        """Generate comprehensive workflow summary"""
        completed_tasks = len([t for t in workflow.tasks if t.status == TaskStatus.COMPLETED])
        failed_tasks = len([t for t in workflow.tasks if t.status == TaskStatus.FAILED])
        total_tasks = len(workflow.tasks)
        
        execution_time = 0
        if workflow.completed_at and workflow.started_at:
            execution_time = (workflow.completed_at - workflow.started_at).total_seconds()
        
        summary_parts = [
            f"Workflow '{workflow.name}' {workflow.status.value}",
            f"Executed {completed_tasks}/{total_tasks} tasks successfully",
            f"Failed tasks: {failed_tasks}",
            f"Total execution time: {execution_time:.2f} seconds"
        ]
        
        if workflow.template_name:
            summary_parts.append(f"Template: {workflow.template_name}")
            
            # Add phase-specific summary
            phase_stats = {}
            for task in workflow.tasks:
                phase = task.metadata.get("phase", "unknown")
                if phase not in phase_stats:
                    phase_stats[phase] = {"total": 0, "completed": 0, "failed": 0}
                
                phase_stats[phase]["total"] += 1
                if task.status == TaskStatus.COMPLETED:
                    phase_stats[phase]["completed"] += 1
                elif task.status == TaskStatus.FAILED:
                    phase_stats[phase]["failed"] += 1
            
            summary_parts.append("Phase breakdown:")
            for phase, stats in phase_stats.items():
                summary_parts.append(f"  {phase}: {stats['completed']}/{stats['total']} completed, {stats['failed']} failed")
        
        return "\n".join(summary_parts)
    
    def _calculate_workflow_progress(self, workflow: Workflow) -> float:
        """Calculate workflow completion percentage"""
        if not workflow.tasks:
            return 0.0
        
        completed_tasks = len([t for t in workflow.tasks if t.status == TaskStatus.COMPLETED])
        return (completed_tasks / len(workflow.tasks)) * 100

class PerformanceMonitor:
    """Monitor and track system performance metrics"""
    
    def __init__(self):
        self.metrics = {
            "total_workflows": 0,
            "successful_workflows": 0,
            "failed_workflows": 0,
            "total_tasks": 0,
            "successful_tasks": 0,
            "failed_tasks": 0,
            "total_execution_time": 0.0,
            "average_workflow_duration": 0.0,
            "average_task_duration": 0.0,
            "agent_performance": {},
            "workflow_template_stats": {}
        }
    
    async def record_workflow_completion(self, workflow: Workflow, success: bool, execution_time: float):
        """Record workflow completion metrics"""
        self.metrics["total_workflows"] += 1
        
        if success:
            self.metrics["successful_workflows"] += 1
            self.metrics["total_execution_time"] += execution_time
            self.metrics["average_workflow_duration"] = (
                self.metrics["total_execution_time"] / self.metrics["successful_workflows"]
            )
        else:
            self.metrics["failed_workflows"] += 1
        
        # Track template-specific stats
        if workflow.template_name:
            template = workflow.template_name
            if template not in self.metrics["workflow_template_stats"]:
                self.metrics["workflow_template_stats"][template] = {
                    "total": 0, "successful": 0, "failed": 0, "avg_duration": 0.0
                }
            
            stats = self.metrics["workflow_template_stats"][template]
            stats["total"] += 1
            if success:
                stats["successful"] += 1
                stats["avg_duration"] = (stats["avg_duration"] * (stats["successful"] - 1) + execution_time) / stats["successful"]
            else:
                stats["failed"] += 1
    
    async def record_task_completion(self, task: Task, agent_id: str, success: bool):
        """Record task completion metrics"""
        self.metrics["total_tasks"] += 1
        
        if success:
            self.metrics["successful_tasks"] += 1
            if task.execution_time:
                total_task_time = self.metrics.get("total_task_time", 0.0) + task.execution_time
                self.metrics["total_task_time"] = total_task_time
                self.metrics["average_task_duration"] = total_task_time / self.metrics["successful_tasks"]
        else:
            self.metrics["failed_tasks"] += 1
        
        # Track agent-specific performance
        if agent_id not in self.metrics["agent_performance"]:
            self.metrics["agent_performance"][agent_id] = {
                "total_tasks": 0, "successful_tasks": 0, "failed_tasks": 0, 
                "total_execution_time": 0.0, "average_execution_time": 0.0
            }
        
        agent_stats = self.metrics["agent_performance"][agent_id]
        agent_stats["total_tasks"] += 1
        
        if success:
            agent_stats["successful_tasks"] += 1
            if task.execution_time:
                agent_stats["total_execution_time"] += task.execution_time
                agent_stats["average_execution_time"] = (
                    agent_stats["total_execution_time"] / agent_stats["successful_tasks"]
                )
        else:
            agent_stats["failed_tasks"] += 1
    
    async def get_summary(self) -> Dict[str, Any]:
        """Get performance summary"""
        success_rate = 0.0
        if self.metrics["total_workflows"] > 0:
            success_rate = self.metrics["successful_workflows"] / self.metrics["total_workflows"]
        
        task_success_rate = 0.0
        if self.metrics["total_tasks"] > 0:
            task_success_rate = self.metrics["successful_tasks"] / self.metrics["total_tasks"]
        
        return {
            "overview": {
                "total_workflows": self.metrics["total_workflows"],
                "successful_workflows": self.metrics["successful_workflows"],
                "failed_workflows": self.metrics["failed_workflows"],
                "workflow_success_rate": f"{success_rate:.2%}",
                "total_tasks": self.metrics["total_tasks"],
                "successful_tasks": self.metrics["successful_tasks"],
                "failed_tasks": self.metrics["failed_tasks"],
                "task_success_rate": f"{task_success_rate:.2%}",
                "average_workflow_duration": f"{self.metrics['average_workflow_duration']:.2f}s",
                "average_task_duration": f"{self.metrics.get('average_task_duration', 0.0):.2f}s"
            },
            "template_performance": self.metrics["workflow_template_stats"],
            "agent_performance": {
                agent_id: {
                    **stats,
                    "success_rate": f"{stats['successful_tasks'] / max(1, stats['total_tasks']):.2%}"
                }
                for agent_id, stats in self.metrics["agent_performance"].items()
            }
        }

class LoadBalancer:
    """Load balancer for optimal agent selection"""
    
    def select_best_agent(self, candidate_agent_ids: List[str], agents: Dict[str, AgentInstance]) -> str:
        """Select the best agent from candidates based on load and performance"""
        if not candidate_agent_ids:
            raise ValueError("No candidate agents provided")
        
        best_agent = None
        best_score = float('-inf')
        
        for agent_id in candidate_agent_ids:
            agent = agents.get(agent_id)
            if not agent:
                continue
            
            score = self._calculate_agent_score(agent)
            if score > best_score:
                best_score = score
                best_agent = agent_id
        
        return best_agent or candidate_agent_ids[0]
    
    def _calculate_agent_score(self, agent: AgentInstance) -> float:
        """Calculate agent suitability score (higher is better)"""
        score = 0.0
        
        # Availability bonus
        if agent.status == "active":
            score += 10.0
        elif agent.status == "idle":
            score += 5.0
        else:
            score -= 5.0  # Busy or inactive penalty
        
        # Performance metrics bonus
        if agent.performance_metrics:
            success_rate = agent.performance_metrics.get("success_rate", 0.5)
            score += success_rate * 5.0
            
            avg_execution_time = agent.performance_metrics.get("average_execution_time", 60.0)
            # Prefer faster agents (inverse relationship)
            score += max(0, 5.0 - (avg_execution_time / 20.0))
        
        # Recent activity bonus
        time_since_activity = (datetime.utcnow() - agent.last_activity).total_seconds()
        activity_bonus = max(0, 3.0 - (time_since_activity / 1800))  # Bonus decreases over 30 minutes
        score += activity_bonus
        
        return score