"""
Unified Dashboard for Claude Code Ecosystem Hub
Central command interface for all integrated systems
"""

from fastapi import FastAPI, Request, WebSocket
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import asyncio
import aiohttp
import json
from pathlib import Path

app = FastAPI(title="Claude Code Ecosystem Hub - Unified Dashboard")

# Setup templates and static files
templates_dir = Path(__file__).parent / "templates"
static_dir = Path(__file__).parent / "static"

templates = Jinja2Templates(directory=str(templates_dir))
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# System configuration
SYSTEM_ENDPOINTS = {
    "autoboros-ai": "http://localhost:8001",
    "aria-system": "http://localhost:8002", 
    "ouroboros-foundation": "http://localhost:8003",
    "ai-film-studio": "http://localhost:8004",
    "grant-engineering": "http://localhost:8005",
    "creator-systems": "http://localhost:8006",
    "ecosystem-orchestrator": "http://localhost:8000"
}

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Main unified dashboard"""
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "page_title": "Claude Code Ecosystem Hub"
    })

@app.get("/systems", response_class=HTMLResponse)
async def systems_overview(request: Request):
    """Systems overview page"""
    return templates.TemplateResponse("systems.html", {
        "request": request,
        "page_title": "Systems Overview"
    })

@app.get("/agents", response_class=HTMLResponse)
async def agents_overview(request: Request):
    """Agents overview page"""
    return templates.TemplateResponse("agents.html", {
        "request": request,
        "page_title": "Agents Overview"
    })

@app.get("/revenue", response_class=HTMLResponse) 
async def revenue_dashboard(request: Request):
    """Revenue dashboard page"""
    return templates.TemplateResponse("revenue.html", {
        "request": request,
        "page_title": "Revenue Dashboard"
    })

@app.get("/analytics", response_class=HTMLResponse)
async def analytics_dashboard(request: Request):
    """Analytics dashboard page"""
    return templates.TemplateResponse("analytics.html", {
        "request": request,
        "page_title": "Analytics Dashboard"
    })

@app.get("/deployment", response_class=HTMLResponse)
async def deployment_center(request: Request):
    """Deployment center page"""
    return templates.TemplateResponse("deployment.html", {
        "request": request,
        "page_title": "Deployment Center"
    })

@app.get("/mcp", response_class=HTMLResponse)
async def mcp_integration(request: Request):
    """MCP integration page"""
    return templates.TemplateResponse("mcp-integration.html", {
        "request": request,
        "page_title": "MCP Integration"
    })

@app.get("/enterprise-scaling", response_class=HTMLResponse)
async def enterprise_scaling(request: Request):
    """Enterprise scaling page"""
    return templates.TemplateResponse("enterprise-scaling.html", {
        "request": request,
        "page_title": "Enterprise Scaling"
    })

@app.get("/advanced-frontend", response_class=HTMLResponse)
async def advanced_frontend(request: Request):
    """Advanced frontend interface"""
    return templates.TemplateResponse("advanced-frontend.html", {
        "request": request,
        "page_title": "Advanced Frontend"
    })

# API Endpoints for dashboard data
@app.get("/api/ecosystem/status")
async def get_ecosystem_status():
    """Get overall ecosystem status"""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{SYSTEM_ENDPOINTS['ecosystem-orchestrator']}/health") as response:
                if response.status == 200:
                    return await response.json()
                else:
                    return {"status": "error", "message": "Orchestrator unreachable"}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/systems/status")
async def get_systems_status():
    """Get status of all systems"""
    status_data = {}
    
    async with aiohttp.ClientSession() as session:
        for system_name, endpoint in SYSTEM_ENDPOINTS.items():
            try:
                async with session.get(f"{endpoint}/health", timeout=5) as response:
                    if response.status == 200:
                        data = await response.json()
                        status_data[system_name] = {
                            "status": "active",
                            "health": data,
                            "endpoint": endpoint
                        }
                    else:
                        status_data[system_name] = {
                            "status": "error",
                            "endpoint": endpoint
                        }
            except Exception as e:
                status_data[system_name] = {
                    "status": "unreachable",
                    "error": str(e),
                    "endpoint": endpoint
                }
    
    return status_data

@app.get("/api/agents/summary")
async def get_agents_summary():
    """Get summary of all agents across systems"""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{SYSTEM_ENDPOINTS['ecosystem-orchestrator']}/agents") as response:
                if response.status == 200:
                    agents_data = await response.json()
                    
                    # Calculate summary statistics
                    total_agents = len(agents_data)
                    by_system = {}
                    by_status = {"active": 0, "idle": 0, "busy": 0, "error": 0}
                    by_department = {}
                    
                    for agent_id, agent in agents_data.items():
                        system = agent.get('system', 'unknown')
                        status = agent.get('status', 'unknown')
                        department = agent.get('department', 'unknown')
                        
                        # Count by system
                        by_system[system] = by_system.get(system, 0) + 1
                        
                        # Count by status
                        if status in by_status:
                            by_status[status] += 1
                        
                        # Count by department
                        by_department[department] = by_department.get(department, 0) + 1
                    
                    return {
                        "total_agents": total_agents,
                        "by_system": by_system,
                        "by_status": by_status,
                        "by_department": by_department,
                        "agents": agents_data
                    }
                else:
                    return {"error": "Failed to fetch agents data"}
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/revenue/summary")
async def get_revenue_summary():
    """Get revenue summary across all systems"""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{SYSTEM_ENDPOINTS['ecosystem-orchestrator']}/revenue/summary") as response:
                if response.status == 200:
                    return await response.json()
                else:
                    return {"error": "Failed to fetch revenue data"}
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/analytics/dashboard")
async def get_analytics_data():
    """Get analytics dashboard data"""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{SYSTEM_ENDPOINTS['ecosystem-orchestrator']}/analytics/dashboard") as response:
                if response.status == 200:
                    return await response.json()
                else:
                    return {"error": "Failed to fetch analytics data"}
    except Exception as e:
        return {"error": str(e)}

@app.post("/api/systems/{system_name}/start")
async def start_system(system_name: str):
    """Start a specific system"""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(f"{SYSTEM_ENDPOINTS['ecosystem-orchestrator']}/components/{system_name}/start") as response:
                return await response.json()
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/api/systems/{system_name}/stop")
async def stop_system(system_name: str):
    """Stop a specific system"""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(f"{SYSTEM_ENDPOINTS['ecosystem-orchestrator']}/components/{system_name}/stop") as response:
                return await response.json()
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket for real-time updates"""
    await websocket.accept()
    
    try:
        while True:
            # Get real-time data
            ecosystem_status = await get_ecosystem_status()
            systems_status = await get_systems_status()
            agents_summary = await get_agents_summary()
            revenue_summary = await get_revenue_summary()
            
            # Send combined update
            update_data = {
                "type": "dashboard_update",
                "timestamp": asyncio.get_event_loop().time(),
                "data": {
                    "ecosystem": ecosystem_status,
                    "systems": systems_status,
                    "agents": agents_summary,
                    "revenue": revenue_summary
                }
            }
            
            await websocket.send_text(json.dumps(update_data))
            await asyncio.sleep(5)  # Update every 5 seconds
            
    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        await websocket.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8010)