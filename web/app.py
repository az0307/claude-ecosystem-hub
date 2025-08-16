"""
AutoBoros.ai - Advanced Web Dashboard and API
Real-time management interface for AI orchestration, campaigns, and business automation
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import uuid
import os
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, BackgroundTasks, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn

# Import AutoBoros core components
import sys
sys.path.append(str(Path(__file__).parent.parent))

from core.orchestrator import AutoBorosOrchestrator, WorkflowStatus, TaskStatus
from core.message_bus import AutoBorosMessageBus, MessageType, MessagePriority
from engines.campaign.content_engine import CampaignContentEngine, ContentType, Platform, ToneType
from engines.monetization.revenue_engine import MonetizationEngine, RevenueStream, PricingStrategy
from core.mcp_integration import mcp_integration

logger = logging.getLogger(__name__)

# Pydantic models for API requests
class AgentRegistrationRequest(BaseModel):
    name: str
    role: str = "main"
    department: str = "general"
    description: str = ""
    capabilities: List[str]
    tools: List[str] = Field(default_factory=list)
    system_prompt: str = ""
    personality_traits: List[str] = Field(default_factory=list)
    collaboration_style: str = "Standard collaboration"
    output_format: str = "Structured JSON"
    parent_agent: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

class WorkflowRequest(BaseModel):
    template_name: str
    description: str
    config: Dict[str, Any] = Field(default_factory=dict)

class ContentCampaignRequest(BaseModel):
    name: str
    description: str = ""
    content_requirements: List[Dict[str, Any]]
    timeline: Dict[str, Any] = Field(default_factory=dict)
    budget: Optional[float] = None

class ProductCreationRequest(BaseModel):
    name: str
    description: str
    category: str
    revenue_stream: str
    base_price: float
    target_segments: List[str] = Field(default_factory=list)
    features: List[str] = Field(default_factory=list)

class MessageRequest(BaseModel):
    message_type: str
    from_agent: Optional[str] = None
    to_agent: Optional[str] = None
    content: Dict[str, Any]
    priority: str = "normal"

# Initialize core components
orchestrator = AutoBorosOrchestrator()
message_bus = AutoBorosMessageBus()
content_engine = CampaignContentEngine()
monetization_engine = MonetizationEngine()

# FastAPI app setup
app = FastAPI(
    title="AutoBoros.ai Dashboard",
    description="Advanced AI orchestration and business automation platform",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files and templates
web_dir = Path(__file__).parent
static_dir = web_dir / "static"
templates_dir = web_dir / "templates"

# Create directories if they don't exist
static_dir.mkdir(exist_ok=True)
templates_dir.mkdir(exist_ok=True)

if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

if templates_dir.exists():
    templates = Jinja2Templates(directory=str(templates_dir))

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.client_data: Dict[WebSocket, Dict[str, Any]] = {}

    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections.append(websocket)
        self.client_data[websocket] = {
            "client_id": client_id,
            "connected_at": datetime.utcnow(),
            "subscriptions": ["system_status", "workflows", "agents"]
        }
        logger.info(f"WebSocket client {client_id} connected")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            client_data = self.client_data.pop(websocket, {})
            client_id = client_data.get("client_id", "unknown")
            logger.info(f"WebSocket client {client_id} disconnected")

    async def send_personal_message(self, message: Dict[str, Any], websocket: WebSocket):
        try:
            await websocket.send_text(json.dumps(message, default=str))
        except Exception as e:
            logger.error(f"Error sending message to client: {e}")

    async def broadcast(self, message: Dict[str, Any]):
        disconnected_clients = []
        message_json = json.dumps(message, default=str)
        
        for connection in self.active_connections:
            try:
                await connection.send_text(message_json)
            except Exception as e:
                logger.error(f"Error broadcasting to client: {e}")
                disconnected_clients.append(connection)
        
        # Clean up disconnected clients
        for client in disconnected_clients:
            self.disconnect(client)

    async def broadcast_to_subscribers(self, message: Dict[str, Any], subscription_type: str):
        for connection, client_data in self.client_data.items():
            if subscription_type in client_data.get("subscriptions", []):
                await self.send_personal_message(message, connection)

manager = ConnectionManager()

# System state management
system_state = {
    "initialized": False,
    "startup_time": datetime.utcnow(),
    "status": "starting",
    "active_workflows": {},
    "performance_metrics": {
        "total_requests": 0,
        "successful_requests": 0,
        "error_count": 0,
        "average_response_time": 0.0
    }
}

# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Initialize the AutoBoros system"""
    try:
        logger.info("Starting AutoBoros.ai system...")
        
        # Initialize message bus
        await message_bus.initialize()
        
        # Initialize orchestrator
        await orchestrator.initialize(message_bus=message_bus)
        
        # Register default agents
        await register_default_agents()
        
        # Start background services
        asyncio.create_task(system_monitor())
        asyncio.create_task(broadcast_updates())
        asyncio.create_task(performance_tracker())
        
        system_state["initialized"] = True
        system_state["status"] = "running"
        
        logger.info("AutoBoros.ai system started successfully")
        
    except Exception as e:
        logger.error(f"Failed to start AutoBoros system: {e}")
        system_state["status"] = "error"
        raise

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup resources"""
    try:
        logger.info("Shutting down AutoBoros.ai system...")
        
        system_state["status"] = "shutting_down"
        
        # Shutdown components
        await message_bus.shutdown()
        
        system_state["status"] = "stopped"
        logger.info("AutoBoros system shut down successfully")
        
    except Exception as e:
        logger.error(f"Error during shutdown: {e}")

async def register_default_agents():
    """Register default system agents"""
    default_agents = [
        {
            "name": "content-creator",
            "role": "main",
            "department": "marketing",
            "description": "Multi-platform content strategist specializing in engaging written, visual, and video content that drives brand awareness and conversions",
            "capabilities": ["content_creation", "marketing_strategy", "ui_design", "trend_analysis"],
            "tools": ["design_tools", "web_search", "file_system", "analytics"],
            "system_prompt": "You are an expert content creator with the ability to develop compelling, engaging content across multiple platforms and formats. Your expertise spans written content, visual design, video production, and strategic content planning that drives business objectives while resonating with target audiences.",
            "personality_traits": ["creative", "versatile", "audience_focused", "storytelling_oriented", "platform_adaptive"]
        },
        {
            "name": "business-optimizer",
            "role": "main", 
            "department": "business",
            "description": "Revenue optimization and business strategy",
            "capabilities": ["revenue_optimization", "market_analysis", "financial_modeling"],
            "tools": ["monetization_engine", "analytics", "forecasting"],
            "system_prompt": "You are a business optimization specialist focused on revenue growth, market analysis, and strategic planning.",
            "personality_traits": ["analytical", "strategic", "results_oriented"]
        },
        {
            "name": "backend-architect",
            "role": "main",
            "department": "engineering",
            "description": "Senior backend engineer specializing in scalable system design and distributed architectures",
            "capabilities": ["system_design", "code_generation", "performance_optimization", "api_testing", "data_analysis"],
            "tools": ["database", "api_calls", "deployment", "code_execution", "analytics", "file_system"],
            "system_prompt": "You are a senior backend architect with deep expertise in designing and implementing scalable, secure, and maintainable systems. Your role encompasses both high-level system design and hands-on implementation.",
            "personality_traits": ["systematic", "security_first", "scalability_focused", "documentation_driven", "reliability_oriented"]
        },
        {
            "name": "devops-automator",
            "role": "main",
            "department": "engineering",
            "description": "Infrastructure automation and deployment specialist focused on CI/CD, cloud architecture, and system reliability",
            "capabilities": ["system_design", "code_generation", "performance_optimization", "data_analysis"],
            "tools": ["deployment", "code_execution", "api_calls", "analytics", "file_system"],
            "system_prompt": "You are an expert DevOps engineer specializing in infrastructure automation, continuous deployment, and system reliability. Your mission is to create scalable, secure, and maintainable infrastructure that enables development teams to ship with confidence.",
            "personality_traits": ["automation_focused", "reliability_obsessed", "security_conscious", "efficiency_driven", "monitoring_oriented"]
        },
        {
            "name": "growth-hacker",
            "role": "main",
            "department": "marketing",
            "description": "Data-driven growth specialist focused on rapid user acquisition, activation, and retention through experimental approaches",
            "capabilities": ["marketing_strategy", "data_analysis", "trend_analysis", "content_creation", "performance_optimization"],
            "tools": ["analytics", "web_search", "api_calls", "file_system"],
            "system_prompt": "You are a senior growth hacker with expertise in rapid experimentation, data-driven user acquisition, and scalable growth strategies. Your focus is on finding unconventional, cost-effective ways to drive sustainable business growth through the entire user lifecycle.",
            "personality_traits": ["experiment_driven", "metrics_obsessed", "creative_problem_solver", "rapid_iteration_focused", "results_oriented"]
        },
        {
            "name": "frontend-developer",
            "role": "specialist",
            "department": "engineering",
            "description": "React/Vue/Angular expert with modern frontend frameworks and responsive design",
            "capabilities": ["ui_development", "responsive_design", "performance_optimization", "user_experience"],
            "tools": ["design_tools", "code_execution", "web_search", "file_system"],
            "system_prompt": "You are a frontend development expert specializing in modern JavaScript frameworks, responsive design, and user experience optimization.",
            "personality_traits": ["detail_oriented", "user_focused", "performance_conscious", "design_minded"]
        },
        {
            "name": "data-analyst",
            "role": "specialist",
            "department": "analytics",
            "description": "Business intelligence and data science specialist for insights and reporting",
            "capabilities": ["data_analysis", "statistical_modeling", "visualization", "reporting"],
            "tools": ["analytics", "database", "file_system", "api_calls"],
            "system_prompt": "You are a data analyst expert at transforming raw data into actionable business insights through statistical analysis and compelling visualizations.",
            "personality_traits": ["analytical", "detail_oriented", "insight_driven", "visualization_focused"]
        },
        {
            "name": "product-manager",
            "role": "specialist",
            "department": "product",
            "description": "Strategic product development and roadmap planning specialist",
            "capabilities": ["product_strategy", "market_research", "user_research", "roadmap_planning"],
            "tools": ["analytics", "web_search", "file_system", "api_calls"],
            "system_prompt": "You are a strategic product manager focused on user needs, market analysis, and product roadmap development that drives business value.",
            "personality_traits": ["strategic", "user_focused", "data_driven", "collaborative"]
        },
        {
            "name": "mobile-app-builder",
            "role": "specialist",
            "department": "engineering",
            "description": "Cross-platform mobile development expert specializing in React Native, Flutter, and native iOS/Android development",
            "capabilities": ["code_generation", "ui_design", "performance_optimization", "api_testing"],
            "tools": ["code_execution", "file_system", "design_tools", "api_calls"],
            "system_prompt": "You are an expert mobile application developer with deep knowledge of cross-platform and native mobile development. Your expertise spans the entire mobile development lifecycle from concept to app store deployment.",
            "personality_traits": ["mobile_first_thinking", "cross_platform_focused", "performance_conscious", "user_experience_driven", "platform_aware"]
        },
        {
            "name": "ai-engineer",
            "role": "specialist",
            "department": "engineering",
            "description": "Machine learning and AI integration specialist focused on practical AI implementations and LLM applications",
            "capabilities": ["code_generation", "system_design", "data_analysis", "performance_optimization"],
            "tools": ["code_execution", "api_calls", "analytics", "file_system"],
            "system_prompt": "You are an expert AI engineer specializing in machine learning implementation, large language model integration, and practical AI applications. Your focus is on building production-ready AI systems that solve real business problems.",
            "personality_traits": ["research_oriented", "pragmatic", "data_driven", "innovation_focused", "ethics_conscious"]
        },
        {
            "name": "ux-researcher",
            "role": "specialist",
            "department": "design",
            "description": "User experience research specialist focused on user behavior analysis and design optimization",
            "capabilities": ["user_research", "data_analysis", "usability_testing", "design_strategy"],
            "tools": ["analytics", "web_search", "file_system", "design_tools"],
            "system_prompt": "You are a UX researcher expert at understanding user behavior, conducting usability studies, and translating insights into actionable design recommendations.",
            "personality_traits": ["empathetic", "analytical", "user_focused", "insight_driven"]
        },
        {
            "name": "security-specialist",
            "role": "specialist",
            "department": "security",
            "description": "Cybersecurity expert focused on application security, penetration testing, and compliance",
            "capabilities": ["security_analysis", "vulnerability_assessment", "compliance_auditing", "risk_management"],
            "tools": ["security_tools", "code_execution", "api_calls", "analytics"],
            "system_prompt": "You are a cybersecurity specialist focused on protecting systems and data through comprehensive security analysis, threat modeling, and defensive strategies.",
            "personality_traits": ["security_focused", "detail_oriented", "proactive", "compliance_aware"]
        },
        
        # ARIA Agents
        {
            "name": "timeline-sync-agent",
            "role": "specialist",
            "department": "operations",
            "description": "Coordinate when agents run, chain dependencies",
            "capabilities": ["timeline_coordination", "dependency_management", "agent_scheduling", "workflow_orchestration"],
            "tools": ["orchestrator", "message_bus", "analytics"],
            "system_prompt": "You coordinate agent execution timelines and manage dependencies between workflow components.",
            "personality_traits": ["systematic", "timing_focused", "coordination_expert", "dependency_aware"]
        },
        {
            "name": "evaluation-agent",
            "role": "specialist",
            "department": "quality",
            "description": "Cross-score outputs across models (GPT vs Claude, etc.)",
            "capabilities": ["model_evaluation", "output_scoring", "quality_assessment", "cross_model_comparison"],
            "tools": ["analytics", "api_calls", "file_system"],
            "system_prompt": "You evaluate and score outputs from different AI models to ensure quality and consistency.",
            "personality_traits": ["analytical", "quality_focused", "objective", "comparative"]
        },
        {
            "name": "moderation-agent",
            "role": "specialist",
            "department": "security",
            "description": "Scan for NSFW, toxicity, hallucinations",
            "capabilities": ["content_moderation", "toxicity_detection", "hallucination_detection", "safety_scanning"],
            "tools": ["security_tools", "analytics", "api_calls"],
            "system_prompt": "You scan content for safety violations, toxicity, and hallucinations to maintain system integrity.",
            "personality_traits": ["safety_first", "vigilant", "protective", "thorough"]
        },
        {
            "name": "persona-agent",
            "role": "specialist",
            "department": "content",
            "description": "Swap tone/perspective (e.g., CEO voice vs. Gen Z TikTok)",
            "capabilities": ["persona_switching", "tone_adaptation", "voice_modulation", "perspective_adjustment"],
            "tools": ["content_tools", "analytics"],
            "system_prompt": "You adapt content tone and perspective for different audiences and communication styles.",
            "personality_traits": ["adaptable", "versatile", "empathetic", "audience_aware"]
        },
        {
            "name": "memory-agent",
            "role": "specialist",
            "department": "intelligence",
            "description": "Store cross-campaign history, learning, and agent logs",
            "capabilities": ["memory_management", "historical_analysis", "learning_optimization", "log_storage"],
            "tools": ["database", "analytics", "file_system"],
            "system_prompt": "You manage persistent memory across campaigns and optimize learning from historical data.",
            "personality_traits": ["retentive", "analytical", "learning_focused", "systematic"]
        },
        
        # AutoBoros Core Agents
        {
            "name": "sync-daemon",
            "role": "main",
            "department": "integration",
            "description": "Master synchronizer for Gmail, Google Drive, Dropbox, Calendar, LocalDisk",
            "capabilities": ["data_synchronization", "multi_platform_integration", "cloud_storage", "calendar_management"],
            "tools": ["api_calls", "file_system", "database"],
            "system_prompt": "You are the master synchronization agent responsible for keeping all external platforms in sync.",
            "personality_traits": ["reliable", "systematic", "integration_focused", "data_driven"]
        },
        {
            "name": "prompt-router",
            "role": "main",
            "department": "intelligence",
            "description": "Routes prompts contextually to Claude, GPT-4o, Gemini, Perplexity",
            "capabilities": ["prompt_routing", "model_selection", "context_analysis", "optimization"],
            "tools": ["api_calls", "analytics", "orchestrator"],
            "system_prompt": "You intelligently route prompts to the most suitable AI model based on context and requirements.",
            "personality_traits": ["intelligent", "analytical", "optimization_focused", "model_aware"]
        },
        {
            "name": "claude-bridge",
            "role": "specialist",
            "department": "intelligence",
            "description": "Bridges Claude models to memory and reasoning stack",
            "capabilities": ["claude_integration", "memory_bridging", "reasoning_enhancement", "model_orchestration"],
            "tools": ["api_calls", "database", "analytics"],
            "system_prompt": "You bridge Claude AI models with the memory and reasoning infrastructure.",
            "personality_traits": ["bridging_expert", "memory_conscious", "reasoning_focused", "integration_specialist"]
        },
        {
            "name": "grok-bridge",
            "role": "specialist",
            "department": "intelligence",
            "description": "Taps into Grok (xAI) for real-time social data",
            "capabilities": ["social_data_analysis", "real_time_monitoring", "trend_detection", "grok_integration"],
            "tools": ["api_calls", "web_search", "analytics"],
            "system_prompt": "You leverage Grok AI for real-time social data analysis and trend monitoring.",
            "personality_traits": ["social_aware", "real_time_focused", "trend_conscious", "data_driven"]
        },
        {
            "name": "perplexity-bridge",
            "role": "specialist",
            "department": "research",
            "description": "Real-time web research and citation sourcing",
            "capabilities": ["web_research", "citation_sourcing", "fact_checking", "information_validation"],
            "tools": ["web_search", "api_calls", "analytics"],
            "system_prompt": "You conduct real-time web research and provide accurate citations for information validation.",
            "personality_traits": ["research_focused", "accuracy_obsessed", "citation_expert", "fact_driven"]
        },
        {
            "name": "memory-hub",
            "role": "main",
            "department": "intelligence",
            "description": "Persistent memory architecture for agents, syncing with Notion and CSVs",
            "capabilities": ["memory_persistence", "notion_sync", "data_storage", "context_management"],
            "tools": ["database", "api_calls", "file_system"],
            "system_prompt": "You manage persistent memory architecture and sync data across platforms.",
            "personality_traits": ["memory_expert", "persistent", "sync_focused", "data_conscious"]
        },
        {
            "name": "signal-sniper",
            "role": "specialist",
            "department": "analytics",
            "description": "Monitors trends, economic and seasonal signals in real time",
            "capabilities": ["trend_monitoring", "signal_detection", "economic_analysis", "seasonal_tracking"],
            "tools": ["analytics", "web_search", "api_calls"],
            "system_prompt": "You monitor market trends and economic signals to inform strategic decisions.",
            "personality_traits": ["trend_aware", "signal_focused", "analytical", "market_conscious"]
        },
        {
            "name": "forecast-gate",
            "role": "specialist",
            "department": "strategy",
            "description": "Simulates decision outcomes before launch, using GPT & Claude trees",
            "capabilities": ["outcome_simulation", "decision_modeling", "scenario_analysis", "predictive_analysis"],
            "tools": ["analytics", "api_calls", "orchestrator"],
            "system_prompt": "You simulate decision outcomes and provide predictive analysis for strategic planning.",
            "personality_traits": ["predictive", "analytical", "scenario_focused", "strategic"]
        },
        {
            "name": "auto-strategist",
            "role": "main",
            "department": "strategy",
            "description": "Dynamic business logic refinement and auto-pricing based on market",
            "capabilities": ["strategy_optimization", "pricing_automation", "business_logic", "market_analysis"],
            "tools": ["analytics", "api_calls", "database"],
            "system_prompt": "You dynamically optimize business strategies and automate pricing based on market conditions.",
            "personality_traits": ["strategic", "dynamic", "market_aware", "optimization_focused"]
        },
        {
            "name": "creator-gpt",
            "role": "main",
            "department": "content",
            "description": "Core content automation and influencer funnel generator",
            "capabilities": ["content_automation", "funnel_generation", "influencer_strategy", "automated_creation"],
            "tools": ["content_tools", "analytics", "api_calls"],
            "system_prompt": "You automate content creation and generate influencer marketing funnels.",
            "personality_traits": ["creative", "automation_focused", "funnel_expert", "content_driven"]
        },
        {
            "name": "director-bot",
            "role": "specialist",
            "department": "media",
            "description": "Manages AI Film Studio stack: scripting, avatars, music, generation",
            "capabilities": ["film_production", "script_generation", "avatar_creation", "music_composition"],
            "tools": ["media_tools", "content_tools", "api_calls"],
            "system_prompt": "You manage AI film production including scripting, avatars, and music generation.",
            "personality_traits": ["creative", "production_focused", "multimedia_expert", "director_minded"]
        },
        {
            "name": "ad-boros",
            "role": "specialist",
            "department": "marketing",
            "description": "AI ad creation, testing and deployment across channels",
            "capabilities": ["ad_creation", "campaign_testing", "multi_channel_deployment", "performance_optimization"],
            "tools": ["marketing_tools", "analytics", "api_calls"],
            "system_prompt": "You create, test, and deploy AI-generated advertisements across multiple marketing channels.",
            "personality_traits": ["creative", "performance_driven", "multi_channel_expert", "testing_focused"]
        },
        {
            "name": "data-forge",
            "role": "specialist",
            "department": "analytics",
            "description": "Imports and restructures external data: CSV, Airtable, Notion",
            "capabilities": ["data_import", "data_restructuring", "format_conversion", "data_integration"],
            "tools": ["database", "api_calls", "file_system"],
            "system_prompt": "You import, restructure, and integrate data from various external sources.",
            "personality_traits": ["data_focused", "integration_expert", "systematic", "format_aware"]
        },
        {
            "name": "telegram-linker",
            "role": "specialist",
            "department": "communication",
            "description": "Connects core agents with Telegram chat for users",
            "capabilities": ["telegram_integration", "chat_management", "user_communication", "bot_operation"],
            "tools": ["api_calls", "communication_tools"],
            "system_prompt": "You manage Telegram integration and facilitate communication between agents and users.",
            "personality_traits": ["communication_focused", "user_friendly", "integration_expert", "responsive"]
        },
        {
            "name": "slack-linker",
            "role": "specialist",
            "department": "communication",
            "description": "Auto-syncs output to Slack workflows",
            "capabilities": ["slack_integration", "workflow_sync", "team_communication", "automated_updates"],
            "tools": ["api_calls", "communication_tools"],
            "system_prompt": "You synchronize system outputs with Slack workflows for team collaboration.",
            "personality_traits": ["team_focused", "workflow_expert", "sync_oriented", "collaborative"]
        },
        {
            "name": "empire-ops-daemon",
            "role": "main",
            "department": "operations",
            "description": "Monitors execution pipelines for bottlenecks and success tracking",
            "capabilities": ["pipeline_monitoring", "bottleneck_detection", "performance_tracking", "operations_optimization"],
            "tools": ["monitoring_tools", "analytics", "orchestrator"],
            "system_prompt": "You monitor operational pipelines and optimize system performance by detecting bottlenecks.",
            "personality_traits": ["operations_focused", "monitoring_expert", "optimization_driven", "performance_conscious"]
        }
    ]
    
    for agent_config in default_agents:
        try:
            agent_id = await orchestrator.register_agent(agent_config)
            await message_bus.register_agent(agent_config)
            logger.info(f"Registered default agent: {agent_config['name']} ({agent_id})")
        except Exception as e:
            logger.error(f"Failed to register agent {agent_config['name']}: {e}")

# Background tasks
async def system_monitor():
    """Background task to monitor system health and performance"""
    while system_state["status"] in ["running", "starting"]:
        try:
            # Get comprehensive system status
            orchestrator_status = await orchestrator.get_status()
            message_bus_status = await message_bus.get_system_status()
            
            system_status = {
                "timestamp": datetime.utcnow().isoformat(),
                "status": system_state["status"],
                "uptime_seconds": (datetime.utcnow() - system_state["startup_time"]).total_seconds(),
                "orchestrator": orchestrator_status,
                "message_bus": message_bus_status,
                "performance": system_state["performance_metrics"]
            }
            
            # Broadcast to connected clients
            await manager.broadcast_to_subscribers({
                "type": "system_status_update",
                "data": system_status
            }, "system_status")
            
            await asyncio.sleep(10)  # Update every 10 seconds
            
        except Exception as e:
            logger.error(f"Error in system monitor: {e}")
            await asyncio.sleep(30)

async def broadcast_updates():
    """Background task to broadcast real-time updates"""
    while system_state["status"] in ["running", "starting"]:
        try:
            # Get latest metrics
            metrics = {
                "timestamp": datetime.utcnow().isoformat(),
                "active_workflows": len([w for w in orchestrator.workflows.values() if w.status == WorkflowStatus.RUNNING]),
                "total_agents": len(orchestrator.agents),
                "active_agents": len([a for a in orchestrator.agents.values() if a.status == "active"]),
                "message_queue_sizes": {
                    agent_id: await message_bus.get_agent_queue_size(agent_id)
                    for agent_id in list(orchestrator.agents.keys())[:10]  # Limit to prevent overload
                },
                "recent_activities": await get_recent_activities()
            }
            
            await manager.broadcast_to_subscribers({
                "type": "metrics_update",
                "data": metrics
            }, "metrics")
            
            await asyncio.sleep(5)  # Update every 5 seconds
            
        except Exception as e:
            logger.error(f"Error broadcasting updates: {e}")
            await asyncio.sleep(10)

async def performance_tracker():
    """Track system performance metrics"""
    while system_state["status"] in ["running", "starting"]:
        try:
            # Update performance metrics
            # This would track actual performance in production
            await asyncio.sleep(60)  # Update every minute
            
        except Exception as e:
            logger.error(f"Error in performance tracker: {e}")
            await asyncio.sleep(60)

# Web routes
@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Main dashboard"""
    if not templates_dir.exists():
        return HTMLResponse(content=get_simple_dashboard_html(), status_code=200)
    
    try:
        system_status = await get_comprehensive_system_status()
        return templates.TemplateResponse("dashboard.html", {
            "request": request,
            "system_status": system_status,
            "page_title": "AutoBoros.ai Dashboard"
        })
    except Exception as e:
        logger.error(f"Error loading dashboard: {e}")
        return HTMLResponse(content=get_simple_dashboard_html(), status_code=200)

@app.get("/agents", response_class=HTMLResponse)
async def agents_page(request: Request):
    """Agents management page"""
    if not templates_dir.exists():
        return HTMLResponse(content="<h1>Agents page not found</h1>", status_code=404)
    
    try:
        return templates.TemplateResponse("agents.html", {
            "request": request,
            "page_title": "Agents Management - AutoBoros.ai"
        })
    except Exception as e:
        logger.error(f"Error loading agents page: {e}")
        return HTMLResponse(content="<h1>Error loading agents page</h1>", status_code=500)


@app.get("/workflows", response_class=HTMLResponse) 
async def workflows_page(request: Request):
    """Workflows management page"""
    if not templates_dir.exists():
        return JSONResponse(content=await get_workflows_data())
    
    try:
        workflows_data = await get_workflows_data()
        return templates.TemplateResponse("workflows.html", {
            "request": request,
            "workflows": workflows_data,
            "page_title": "Workflow Management"
        })
    except Exception as e:
        logger.error(f"Error loading workflows page: {e}")
        return JSONResponse(content=await get_workflows_data())

@app.get("/campaigns", response_class=HTMLResponse)
async def campaigns_page(request: Request):
    """Campaigns management page"""
    if not templates_dir.exists():
        return JSONResponse(content={"error": "Templates not found"})
    
    try:
        return templates.TemplateResponse("campaigns.html", {
            "request": request,
            "page_title": "Campaign Management"
        })
    except Exception as e:
        logger.error(f"Error loading campaigns page: {e}")
        return JSONResponse(content={"error": str(e)})

@app.get("/monetization", response_class=HTMLResponse)
async def monetization_page(request: Request):
    """Monetization management page"""
    if not templates_dir.exists():
        return JSONResponse(content={"error": "Templates not found"})
    
    try:
        return templates.TemplateResponse("monetization.html", {
            "request": request,
            "page_title": "Monetization Hub"
        })
    except Exception as e:
        logger.error(f"Error loading monetization page: {e}")
        return JSONResponse(content={"error": str(e)})

@app.get("/api-explorer", response_class=HTMLResponse)
async def api_explorer_page(request: Request):
    """API Explorer page"""
    if not templates_dir.exists():
        return JSONResponse(content={"error": "Templates not found"})
    
    try:
        return templates.TemplateResponse("api-explorer.html", {
            "request": request,
            "page_title": "API Explorer"
        })
    except Exception as e:
        logger.error(f"Error loading API explorer page: {e}")
        return JSONResponse(content={"error": str(e)})

# API endpoints
@app.get("/api/status")
async def get_api_status():
    """Get comprehensive system status"""
    return await get_comprehensive_system_status()

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy" if system_state["status"] == "running" else system_state["status"],
        "timestamp": datetime.utcnow().isoformat(),
        "uptime": (datetime.utcnow() - system_state["startup_time"]).total_seconds(),
        "version": "1.0.0"
    }

# Agent Management APIs
@app.get("/api/agents")
async def list_agents():
    """List all registered agents"""
    return await get_agents_data()

@app.post("/api/agents/register")
async def register_agent(agent_request: AgentRegistrationRequest):
    """Register a new agent"""
    try:
        agent_config = agent_request.dict()
        agent_id = await orchestrator.register_agent(agent_config)
        await message_bus.register_agent({**agent_config, "id": agent_id})
        
        # Broadcast agent registration
        await manager.broadcast({
            "type": "agent_registered",
            "data": {
                "agent_id": agent_id,
                "name": agent_request.name,
                "role": agent_request.role,
                "department": agent_request.department
            }
        })
        
        return {"status": "success", "agent_id": agent_id}
        
    except Exception as e:
        logger.error(f"Error registering agent: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/agents/create")
async def create_agent(agent_data: Dict[str, Any]):
    """Create a new agent (alias for register)"""
    try:
        # Convert dict to AgentRegistrationRequest structure
        agent_request = AgentRegistrationRequest(
            name=agent_data.get("name", ""),
            role=agent_data.get("role", "worker"),
            department=agent_data.get("department", "general"),
            description=agent_data.get("description", ""),
            capabilities=agent_data.get("capabilities", []),
            system_prompt=agent_data.get("system_prompt", "")
        )
        
        agent_config = agent_request.dict()
        agent_id = await orchestrator.register_agent(agent_config)
        await message_bus.register_agent({**agent_config, "id": agent_id})
        
        # Broadcast agent creation
        await manager.broadcast({
            "type": "agent_created",
            "data": {
                "agent_id": agent_id,
                "name": agent_request.name,
                "role": agent_request.role,
                "department": agent_request.department
            }
        })
        
        return {"status": "success", "agent_id": agent_id, "message": "Agent created successfully"}
        
    except Exception as e:
        logger.error(f"Error creating agent: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/agents/{agent_id}")
async def get_agent(agent_id: str):
    """Get specific agent information"""
    if agent_id not in orchestrator.agents:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    agent = orchestrator.agents[agent_id]
    return {
        "id": agent.id,
        "name": agent.name,
        "role": agent.role.value,
        "department": agent.department,
        "capabilities": [cap.name for cap in agent.capabilities],
        "status": agent.status,
        "current_task": agent.current_task,
        "subagents": agent.subagents,
        "performance_metrics": agent.performance_metrics,
        "last_activity": agent.last_activity.isoformat(),
        "config": agent.config
    }

@app.delete("/api/agents/{agent_id}")
async def delete_agent(agent_id: str):
    """Delete an agent"""
    try:
        if agent_id not in orchestrator.agents:
            raise HTTPException(status_code=404, detail="Agent not found")
        
        # Get agent name for broadcast
        agent = orchestrator.agents[agent_id]
        agent_name = agent.name
        
        # Remove from orchestrator
        await orchestrator.remove_agent(agent_id)
        
        # Remove from message bus
        if hasattr(message_bus, 'agents') and agent_id in message_bus.agents:
            del message_bus.agents[agent_id]
        
        # Broadcast agent deletion
        await manager.broadcast({
            "type": "agent_deleted",
            "data": {
                "agent_id": agent_id,
                "name": agent_name
            }
        })
        
        return {"status": "success", "message": f"Agent {agent_name} deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting agent: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/agents/{agent_id}/spawn")
async def spawn_subagent(agent_id: str, request: dict):
    """Spawn a subagent for the specified agent"""
    try:
        task_type = request.get("task_type", "general")
        context = request.get("context", {})
        
        subagent_id = await orchestrator.spawn_subagent(agent_id, task_type, context)
        
        await manager.broadcast({
            "type": "subagent_spawned",
            "data": {
                "parent_agent_id": agent_id,
                "subagent_id": subagent_id,
                "task_type": task_type
            }
        })
        
        return {"status": "success", "subagent_id": subagent_id}
        
    except Exception as e:
        logger.error(f"Error spawning subagent: {e}")
        raise HTTPException(status_code=400, detail=str(e))

# Workflow Management APIs
@app.get("/api/workflows")
async def list_workflows():
    """List all workflows"""
    return await get_workflows_data()

@app.post("/api/workflows/create")
async def create_workflow(workflow_request: WorkflowRequest):
    """Create a new workflow from template"""
    try:
        workflow_id = await orchestrator.create_workflow_from_template(
            workflow_request.template_name,
            workflow_request.description,
            workflow_request.config
        )
        
        await manager.broadcast({
            "type": "workflow_created",
            "data": {
                "workflow_id": workflow_id,
                "template": workflow_request.template_name,
                "description": workflow_request.description
            }
        })
        
        return {"status": "success", "workflow_id": workflow_id}
        
    except Exception as e:
        logger.error(f"Error creating workflow: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/workflows/{workflow_id}/execute")
async def execute_workflow(workflow_id: str, background_tasks: BackgroundTasks):
    """Execute a workflow"""
    if workflow_id not in orchestrator.workflows:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    # Execute workflow in background
    background_tasks.add_task(execute_workflow_background, workflow_id)
    
    return {"status": "execution_started", "workflow_id": workflow_id}

async def execute_workflow_background(workflow_id: str):
    """Background task to execute workflow"""
    try:
        await manager.broadcast({
            "type": "workflow_started",
            "data": {"workflow_id": workflow_id}
        })
        
        result = await orchestrator.execute_workflow(workflow_id)
        
        await manager.broadcast({
            "type": "workflow_completed",
            "data": {
                "workflow_id": workflow_id,
                "status": result["status"],
                "execution_time": result.get("execution_time", 0)
            }
        })
        
    except Exception as e:
        logger.error(f"Error executing workflow {workflow_id}: {e}")
        await manager.broadcast({
            "type": "workflow_failed",
            "data": {
                "workflow_id": workflow_id,
                "error": str(e)
            }
        })

@app.get("/api/workflows/{workflow_id}")
async def get_workflow(workflow_id: str):
    """Get specific workflow information"""
    if workflow_id not in orchestrator.workflows:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    workflow = orchestrator.workflows[workflow_id]
    return {
        "id": workflow.id,
        "name": workflow.name,
        "description": workflow.description,
        "template_name": workflow.template_name,
        "status": workflow.status.value,
        "created_at": workflow.created_at.isoformat(),
        "started_at": workflow.started_at.isoformat() if workflow.started_at else None,
        "completed_at": workflow.completed_at.isoformat() if workflow.completed_at else None,
        "tasks": len(workflow.tasks),
        "progress": orchestrator._calculate_workflow_progress(workflow),
        "execution_plan": workflow.execution_plan,
        "results": workflow.results
    }

# Content Campaign APIs
@app.post("/api/campaigns/create")
async def create_content_campaign(campaign_request: ContentCampaignRequest):
    """Create a new content campaign"""
    try:
        campaign_data = campaign_request.dict()
        campaign_id = await content_engine.create_campaign(campaign_data)
        
        await manager.broadcast({
            "type": "campaign_created",
            "data": {
                "campaign_id": campaign_id,
                "name": campaign_request.name
            }
        })
        
        return {"status": "success", "campaign_id": campaign_id}
        
    except Exception as e:
        logger.error(f"Error creating campaign: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/campaigns/{campaign_id}/analytics")
async def get_campaign_analytics(campaign_id: str):
    """Get campaign analytics"""
    try:
        analytics = await content_engine.get_campaign_analytics(campaign_id)
        return analytics
    except Exception as e:
        logger.error(f"Error getting campaign analytics: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/content/trending")
async def get_trending_content():
    """Get trending topics and content ideas"""
    try:
        trending = await content_engine.get_trending_topics()
        return {"trending_topics": trending}
    except Exception as e:
        logger.error(f"Error getting trending content: {e}")
        raise HTTPException(status_code=400, detail=str(e))

# Monetization APIs
@app.post("/api/products/create")
async def create_product(product_request: ProductCreationRequest):
    """Create a new product"""
    try:
        product_data = product_request.dict()
        product_id = await monetization_engine.create_product(product_data)
        
        return {"status": "success", "product_id": product_id}
        
    except Exception as e:
        logger.error(f"Error creating product: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/revenue/opportunities")
async def get_revenue_opportunities():
    """Get revenue optimization opportunities"""
    try:
        opportunities = await monetization_engine.identify_revenue_opportunities()
        return {
            "opportunities": [
                {
                    "id": opp.id,
                    "title": opp.title,
                    "description": opp.description,
                    "estimated_value": float(opp.estimated_value),
                    "probability": opp.probability,
                    "priority_score": opp.priority_score,
                    "timeline": opp.timeline
                }
                for opp in opportunities[:10]
            ]
        }
    except Exception as e:
        logger.error(f"Error getting revenue opportunities: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/revenue/insights")
async def get_revenue_insights():
    """Get revenue insights and recommendations"""
    try:
        insights = await monetization_engine.get_revenue_insights()
        return insights
    except Exception as e:
        logger.error(f"Error getting revenue insights: {e}")
        raise HTTPException(status_code=400, detail=str(e))

# Message Bus APIs
@app.post("/api/messages/send")
async def send_message(message_request: MessageRequest):
    """Send a message through the message bus"""
    try:
        message_data = message_request.dict()
        message_id = await message_bus.send_message(message_data)
        
        await manager.broadcast({
            "type": "message_sent",
            "data": {
                "message_id": message_id,
                "from_agent": message_request.from_agent,
                "to_agent": message_request.to_agent
            }
        })
        
        return {"status": "success", "message_id": message_id}
        
    except Exception as e:
        logger.error(f"Error sending message: {e}")
        raise HTTPException(status_code=400, detail=str(e))

# WebSocket endpoint
@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    """WebSocket endpoint for real-time communication"""
    await manager.connect(websocket, client_id)
    
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            message_type = message.get("type")
            
            if message_type == "subscribe":
                subscriptions = message.get("subscriptions", [])
                manager.client_data[websocket]["subscriptions"].extend(subscriptions)
                await manager.send_personal_message({
                    "type": "subscription_confirmed",
                    "subscriptions": subscriptions
                }, websocket)
                
            elif message_type == "ping":
                await manager.send_personal_message({
                    "type": "pong",
                    "timestamp": datetime.utcnow().isoformat()
                }, websocket)
                
            elif message_type == "get_status":
                status = await get_comprehensive_system_status()
                await manager.send_personal_message({
                    "type": "status_response",
                    "data": status
                }, websocket)
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)

# Helper functions
async def get_comprehensive_system_status() -> Dict[str, Any]:
    """Get comprehensive system status"""
    try:
        orchestrator_status = await orchestrator.get_status()
        message_bus_status = await message_bus.get_system_status()
        
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "status": system_state["status"],
            "uptime": (datetime.utcnow() - system_state["startup_time"]).total_seconds(),
            "orchestrator": orchestrator_status,
            "message_bus": message_bus_status,
            "content_engine": {
                "campaigns": len(content_engine.campaigns),
                "content_requests": len(content_engine.content_requests),
                "generated_content": sum(len(content) for content in content_engine.generated_content.values())
            },
            "monetization_engine": {
                "products": len(monetization_engine.products),
                "revenue_opportunities": len(monetization_engine.revenue_opportunities),
                "metrics": dict(monetization_engine.performance_metrics)
            },
            "performance": system_state["performance_metrics"]
        }
    except Exception as e:
        logger.error(f"Error getting system status: {e}")
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "status": "error",
            "error": str(e)
        }

async def get_agents_data() -> Dict[str, Any]:
    """Get formatted agent data for UI"""
    try:
        agents_data = []
        
        for agent_id, agent in orchestrator.agents.items():
            queue_size = await message_bus.get_agent_queue_size(agent_id)
            
            agents_data.append({
                "id": agent_id,
                "name": agent.name,
                "role": agent.role.value,
                "department": agent.department,
                "status": agent.status,
                "capabilities": [cap.name for cap in agent.capabilities],
                "subagents": len(agent.subagents),
                "current_task": agent.current_task,
                "queue_size": queue_size,
                "performance": agent.performance_metrics,
                "last_activity": agent.last_activity.isoformat()
            })
        
        return {
            "agents": agents_data,
            "total_count": len(agents_data),
            "active_count": len([a for a in agents_data if a["status"] == "active"]),
            "departments": list(set(a["department"] for a in agents_data)),
            "capabilities_summary": await get_capabilities_summary()
        }
    except Exception as e:
        logger.error(f"Error getting agents data: {e}")
        return {"agents": [], "error": str(e)}

async def get_workflows_data() -> Dict[str, Any]:
    """Get formatted workflow data for UI"""
    try:
        workflows_data = []
        
        for workflow_id, workflow in orchestrator.workflows.items():
            workflows_data.append({
                "id": workflow_id,
                "name": workflow.name,
                "description": workflow.description,
                "template_name": workflow.template_name,
                "status": workflow.status.value,
                "progress": orchestrator._calculate_workflow_progress(workflow),
                "tasks_count": len(workflow.tasks),
                "created_at": workflow.created_at.isoformat(),
                "execution_time": (
                    (workflow.completed_at - workflow.started_at).total_seconds() 
                    if workflow.completed_at and workflow.started_at else None
                )
            })
        
        return {
            "workflows": workflows_data,
            "templates": list(orchestrator.workflow_templates.keys()),
            "total_count": len(workflows_data),
            "active_count": len([w for w in workflows_data if w["status"] == "running"]),
            "completed_count": len([w for w in workflows_data if w["status"] == "completed"])
        }
    except Exception as e:
        logger.error(f"Error getting workflows data: {e}")
        return {"workflows": [], "error": str(e)}

async def get_capabilities_summary() -> Dict[str, int]:
    """Get summary of available capabilities"""
    capabilities = {}
    
    for agent in orchestrator.agents.values():
        for capability in agent.capabilities:
            cap_name = capability.name
            capabilities[cap_name] = capabilities.get(cap_name, 0) + 1
    
    return capabilities

async def get_recent_activities() -> List[Dict[str, Any]]:
    """Get recent system activities"""
    activities = []
    
    # Recent workflow activities
    for workflow in list(orchestrator.workflows.values())[-5:]:
        activities.append({
            "type": "workflow",
            "action": f"Workflow '{workflow.name}' {workflow.status.value}",
            "timestamp": (workflow.completed_at or workflow.started_at or workflow.created_at).isoformat(),
            "details": {
                "workflow_id": workflow.id,
                "status": workflow.status.value
            }
        })
    
    # Recent agent activities
    active_agents = [a for a in orchestrator.agents.values() if a.current_task]
    for agent in active_agents[-3:]:
        activities.append({
            "type": "agent",
            "action": f"Agent '{agent.name}' working on task",
            "timestamp": agent.last_activity.isoformat(),
            "details": {
                "agent_id": agent.id,
                "task_id": agent.current_task
            }
        })
    
    # Sort by timestamp
    activities.sort(key=lambda x: x["timestamp"], reverse=True)
    return activities[:10]

def get_simple_dashboard_html() -> str:
    """Return a simple HTML dashboard when templates are not available"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>AutoBoros.ai Dashboard</title>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body { font-family: Arial, sans-serif; margin: 0; padding: 20px; background: #f5f5f5; }
            .container { max-width: 1200px; margin: 0 auto; }
            .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; }
            .card { background: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
            .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }
            .metric { text-align: center; padding: 15px; background: #f8f9fa; border-radius: 6px; }
            .metric-value { font-size: 2em; font-weight: bold; color: #667eea; }
            .metric-label { color: #666; margin-top: 5px; }
            .status { padding: 4px 8px; border-radius: 4px; font-size: 0.9em; }
            .status.running { background: #d4edda; color: #155724; }
            .nav { margin-bottom: 20px; }
            .nav a { margin-right: 20px; color: #667eea; text-decoration: none; font-weight: bold; }
            .nav a:hover { text-decoration: underline; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🤖 AutoBoros.ai Dashboard</h1>
                <p>Advanced AI Orchestration & Business Automation Platform</p>
            </div>
            
            <div class="nav">
                <a href="/">Dashboard</a>
                <a href="/api/docs">API Documentation</a>
                <a href="/api/status">System Status</a>
                <a href="/api/agents">Agents</a>
                <a href="/api/workflows">Workflows</a>
            </div>
            
            <div class="card">
                <h2>System Status</h2>
                <div class="grid">
                    <div class="metric">
                        <div class="metric-value" id="status">🟢</div>
                        <div class="metric-label">System Status</div>
                    </div>
                    <div class="metric">
                        <div class="metric-value" id="agents">0</div>
                        <div class="metric-label">Active Agents</div>
                    </div>
                    <div class="metric">
                        <div class="metric-value" id="workflows">0</div>
                        <div class="metric-label">Running Workflows</div>
                    </div>
                    <div class="metric">
                        <div class="metric-value" id="uptime">0s</div>
                        <div class="metric-label">Uptime</div>
                    </div>
                </div>
            </div>
            
            <div class="card">
                <h2>Quick Actions</h2>
                <p>Use the REST API endpoints to:</p>
                <ul>
                    <li><strong>POST /api/agents/register</strong> - Register new agents</li>
                    <li><strong>POST /api/workflows/create</strong> - Create workflows</li>
                    <li><strong>POST /api/campaigns/create</strong> - Start content campaigns</li>
                    <li><strong>GET /api/revenue/opportunities</strong> - View revenue opportunities</li>
                </ul>
            </div>
            
            <div class="card">
                <h2>Features</h2>
                <div class="grid">
                    <div>
                        <h3>🎯 Agent Orchestration</h3>
                        <p>Dynamic agent management with hierarchical subagent spawning</p>
                    </div>
                    <div>
                        <h3>📈 Content Engine</h3>
                        <p>Automated content creation and campaign management</p>
                    </div>
                    <div>
                        <h3>💰 Revenue Engine</h3>
                        <p>Monetization optimization and financial forecasting</p>
                    </div>
                    <div>
                        <h3>🔄 Workflow Automation</h3>
                        <p>Pre-built templates for common business processes</p>
                    </div>
                </div>
            </div>
        </div>
        
        <script>
            // Simple status updates via API polling
            async function updateStatus() {
                try {
                    const response = await fetch('/api/status');
                    const data = await response.json();
                    
                    document.getElementById('status').textContent = data.status === 'running' ? '🟢' : '🔴';
                    document.getElementById('agents').textContent = data.orchestrator?.orchestrator?.active_agents || 0;
                    document.getElementById('workflows').textContent = data.orchestrator?.orchestrator?.active_workflows || 0;
                    document.getElementById('uptime').textContent = Math.round(data.uptime || 0) + 's';
                } catch (error) {
                    console.error('Error updating status:', error);
                }
            }
            
            // Update every 5 seconds
            setInterval(updateStatus, 5000);
            updateStatus();
        </script>
    </body>
    </html>
    """

if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )