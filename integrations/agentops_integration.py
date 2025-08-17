"""
AgentOps Integration for Claude Code Ecosystem Hub
Provides AI agent monitoring, LLM cost tracking, and performance benchmarking
"""

import os
import asyncio
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import json

# AgentOps integration (install with: pip install agentops)
try:
    import agentops
    AGENTOPS_AVAILABLE = True
except ImportError:
    AGENTOPS_AVAILABLE = False
    print("AgentOps not available. Install with: pip install agentops")

logger = logging.getLogger(__name__)

@dataclass
class AgentMetrics:
    agent_id: str
    agent_type: str
    task_count: int = 0
    success_count: int = 0
    failure_count: int = 0
    total_cost: float = 0.0
    avg_response_time: float = 0.0
    last_activity: datetime = None

class AgentOpsMonitoring:
    """
    Comprehensive agent monitoring and cost tracking using AgentOps
    """
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv('AGENTOPS_API_KEY')
        self.enabled = AGENTOPS_AVAILABLE and self.api_key
        self.agent_metrics: Dict[str, AgentMetrics] = {}
        self.session_active = False
        
        if self.enabled:
            self._initialize_agentops()
        else:
            logger.warning("AgentOps monitoring disabled. Set AGENTOPS_API_KEY environment variable.")
    
    def _initialize_agentops(self):
        """Initialize AgentOps monitoring session"""
        try:
            agentops.init(
                api_key=self.api_key,
                tags=['claude-ecosystem', 'production', 'enterprise'],
                auto_start_session=True
            )
            self.session_active = True
            logger.info("AgentOps monitoring initialized successfully")
            
            # Record ecosystem startup
            agentops.record(
                event_type='ecosystem_startup',
                data={
                    'timestamp': datetime.now().isoformat(),
                    'ecosystem_version': '1.0.0',
                    'total_agents': len(self.agent_metrics)
                }
            )
            
        except Exception as e:
            logger.error(f"Failed to initialize AgentOps: {e}")
            self.enabled = False
    
    async def track_agent_task(self, agent_id: str, agent_type: str, 
                              task_data: Dict[str, Any]) -> str:
        """
        Track start of agent task execution
        Returns task_id for tracking completion
        """
        if not self.enabled:
            return None
            
        try:
            task_id = f"{agent_id}_{datetime.now().timestamp()}"
            
            # Initialize agent metrics if not exists
            if agent_id not in self.agent_metrics:
                self.agent_metrics[agent_id] = AgentMetrics(
                    agent_id=agent_id,
                    agent_type=agent_type,
                    last_activity=datetime.now()
                )
            
            # Record task start
            agentops.record(
                event_type='task_start',
                data={
                    'task_id': task_id,
                    'agent_id': agent_id,
                    'agent_type': agent_type,
                    'task_type': task_data.get('type', 'unknown'),
                    'parameters': task_data.get('parameters', {}),
                    'timestamp': datetime.now().isoformat()
                }
            )
            
            # Update metrics
            self.agent_metrics[agent_id].task_count += 1
            self.agent_metrics[agent_id].last_activity = datetime.now()
            
            return task_id
            
        except Exception as e:
            logger.error(f"Error tracking agent task: {e}")
            return None
    
    async def track_task_completion(self, task_id: str, agent_id: str, 
                                   result: Dict[str, Any], cost: float = 0.0):
        """Track completion of agent task with results and cost"""
        if not self.enabled or not task_id:
            return
            
        try:
            success = result.get('success', False)
            response_time = result.get('response_time', 0.0)
            
            # Record task completion
            agentops.record(
                event_type='task_completion',
                data={
                    'task_id': task_id,
                    'agent_id': agent_id,
                    'success': success,
                    'response_time': response_time,
                    'cost': cost,
                    'result_data': result.get('data', {}),
                    'error': result.get('error', None),
                    'timestamp': datetime.now().isoformat()
                }
            )
            
            # Update agent metrics
            if agent_id in self.agent_metrics:
                metrics = self.agent_metrics[agent_id]
                if success:
                    metrics.success_count += 1
                else:
                    metrics.failure_count += 1
                
                metrics.total_cost += cost
                
                # Update average response time
                if metrics.success_count > 0:
                    total_time = metrics.avg_response_time * (metrics.success_count - 1) + response_time
                    metrics.avg_response_time = total_time / metrics.success_count
                
                metrics.last_activity = datetime.now()
            
        except Exception as e:
            logger.error(f"Error tracking task completion: {e}")
    
    async def track_revenue_event(self, agent_id: str, revenue_amount: float, 
                                 revenue_type: str, metadata: Dict[str, Any] = None):
        """Track revenue generation events"""
        if not self.enabled:
            return
            
        try:
            agentops.record(
                event_type='revenue_generated',
                data={
                    'agent_id': agent_id,
                    'amount': revenue_amount,
                    'revenue_type': revenue_type,
                    'currency': metadata.get('currency', 'USD'),
                    'customer_id': metadata.get('customer_id'),
                    'product_id': metadata.get('product_id'),
                    'timestamp': datetime.now().isoformat(),
                    'metadata': metadata or {}
                }
            )
            
        except Exception as e:
            logger.error(f"Error tracking revenue event: {e}")
    
    async def track_system_metrics(self, metrics: Dict[str, Any]):
        """Track system-wide performance metrics"""
        if not self.enabled:
            return
            
        try:
            agentops.record(
                event_type='system_metrics',
                data={
                    'cpu_usage': metrics.get('cpu_usage', 0),
                    'memory_usage': metrics.get('memory_usage', 0),
                    'active_agents': metrics.get('active_agents', 0),
                    'requests_per_second': metrics.get('requests_per_second', 0),
                    'response_time_avg': metrics.get('response_time_avg', 0),
                    'error_rate': metrics.get('error_rate', 0),
                    'timestamp': datetime.now().isoformat()
                }
            )
            
        except Exception as e:
            logger.error(f"Error tracking system metrics: {e}")
    
    def get_agent_performance_summary(self, agent_id: str = None) -> Dict[str, Any]:
        """Get performance summary for specific agent or all agents"""
        if agent_id:
            if agent_id in self.agent_metrics:
                metrics = self.agent_metrics[agent_id]
                return {
                    'agent_id': metrics.agent_id,
                    'agent_type': metrics.agent_type,
                    'task_count': metrics.task_count,
                    'success_rate': metrics.success_count / metrics.task_count if metrics.task_count > 0 else 0,
                    'total_cost': metrics.total_cost,
                    'avg_cost_per_task': metrics.total_cost / metrics.task_count if metrics.task_count > 0 else 0,
                    'avg_response_time': metrics.avg_response_time,
                    'last_activity': metrics.last_activity.isoformat() if metrics.last_activity else None
                }
            return {}
        
        # Return summary for all agents
        total_tasks = sum(m.task_count for m in self.agent_metrics.values())
        total_success = sum(m.success_count for m in self.agent_metrics.values())
        total_cost = sum(m.total_cost for m in self.agent_metrics.values())
        
        return {
            'total_agents': len(self.agent_metrics),
            'total_tasks': total_tasks,
            'overall_success_rate': total_success / total_tasks if total_tasks > 0 else 0,
            'total_cost': total_cost,
            'avg_cost_per_task': total_cost / total_tasks if total_tasks > 0 else 0,
            'agents': [self.get_agent_performance_summary(aid) for aid in self.agent_metrics.keys()]
        }
    
    def get_cost_breakdown(self, time_period: str = '24h') -> Dict[str, Any]:
        """Get cost breakdown by agent type and time period"""
        if not self.enabled:
            return {'error': 'AgentOps not enabled'}
        
        # Calculate time threshold
        now = datetime.now()
        if time_period == '24h':
            threshold = now - timedelta(hours=24)
        elif time_period == '7d':
            threshold = now - timedelta(days=7)
        elif time_period == '30d':
            threshold = now - timedelta(days=30)
        else:
            threshold = now - timedelta(hours=24)
        
        # Filter agents by activity
        active_agents = {
            aid: metrics for aid, metrics in self.agent_metrics.items()
            if metrics.last_activity and metrics.last_activity >= threshold
        }
        
        # Group by agent type
        cost_by_type = {}
        for metrics in active_agents.values():
            agent_type = metrics.agent_type
            if agent_type not in cost_by_type:
                cost_by_type[agent_type] = {
                    'total_cost': 0,
                    'task_count': 0,
                    'agent_count': 0
                }
            
            cost_by_type[agent_type]['total_cost'] += metrics.total_cost
            cost_by_type[agent_type]['task_count'] += metrics.task_count
            cost_by_type[agent_type]['agent_count'] += 1
        
        return {
            'time_period': time_period,
            'total_cost': sum(data['total_cost'] for data in cost_by_type.values()),
            'cost_by_type': cost_by_type,
            'active_agents': len(active_agents)
        }
    
    async def generate_performance_report(self) -> Dict[str, Any]:
        """Generate comprehensive performance report"""
        try:
            summary = self.get_agent_performance_summary()
            cost_breakdown = self.get_cost_breakdown('24h')
            
            # Calculate additional metrics
            top_performers = sorted(
                [self.get_agent_performance_summary(aid) for aid in self.agent_metrics.keys()],
                key=lambda x: x.get('success_rate', 0) * x.get('task_count', 0),
                reverse=True
            )[:5]
            
            cost_efficiency = sorted(
                [self.get_agent_performance_summary(aid) for aid in self.agent_metrics.keys()],
                key=lambda x: x.get('avg_cost_per_task', float('inf'))
            )[:5]
            
            return {
                'report_timestamp': datetime.now().isoformat(),
                'summary': summary,
                'cost_breakdown': cost_breakdown,
                'top_performers': top_performers,
                'most_cost_efficient': cost_efficiency,
                'monitoring_status': {
                    'agentops_enabled': self.enabled,
                    'session_active': self.session_active,
                    'tracked_agents': len(self.agent_metrics)
                }
            }
            
        except Exception as e:
            logger.error(f"Error generating performance report: {e}")
            return {'error': str(e)}
    
    async def close_session(self):
        """Close AgentOps monitoring session"""
        if self.enabled and self.session_active:
            try:
                # Record final metrics
                final_summary = self.get_agent_performance_summary()
                agentops.record(
                    event_type='ecosystem_shutdown',
                    data={
                        'timestamp': datetime.now().isoformat(),
                        'final_metrics': final_summary
                    }
                )
                
                agentops.end_session('Success')
                self.session_active = False
                logger.info("AgentOps session closed successfully")
                
            except Exception as e:
                logger.error(f"Error closing AgentOps session: {e}")

# Global instance for the ecosystem
agent_monitoring = AgentOpsMonitoring()

# Usage example and integration helpers
class EcosystemAgentWrapper:
    """Wrapper class to automatically track agent operations"""
    
    def __init__(self, agent_id: str, agent_type: str, agent_instance):
        self.agent_id = agent_id
        self.agent_type = agent_type
        self.agent = agent_instance
        self.monitoring = agent_monitoring
    
    async def execute_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute agent task with automatic monitoring"""
        task_id = await self.monitoring.track_agent_task(
            self.agent_id, self.agent_type, task_data
        )
        
        start_time = datetime.now()
        
        try:
            # Execute the actual agent task
            result = await self.agent.execute(task_data)
            
            # Calculate metrics
            end_time = datetime.now()
            response_time = (end_time - start_time).total_seconds()
            
            # Estimate cost based on task complexity (simplified)
            estimated_cost = self._estimate_task_cost(task_data, response_time)
            
            # Track completion
            await self.monitoring.track_task_completion(
                task_id, self.agent_id,
                {
                    'success': True,
                    'response_time': response_time,
                    'data': result
                },
                cost=estimated_cost
            )
            
            return {'success': True, 'data': result, 'cost': estimated_cost}
            
        except Exception as e:
            # Track failure
            await self.monitoring.track_task_completion(
                task_id, self.agent_id,
                {
                    'success': False,
                    'response_time': (datetime.now() - start_time).total_seconds(),
                    'error': str(e)
                }
            )
            
            return {'success': False, 'error': str(e)}
    
    def _estimate_task_cost(self, task_data: Dict[str, Any], response_time: float) -> float:
        """Estimate task cost based on complexity and response time"""
        base_cost = 0.01  # Base cost per task
        
        # Add cost based on task complexity
        complexity_multiplier = {
            'simple': 1.0,
            'medium': 2.0,
            'complex': 5.0
        }.get(task_data.get('complexity', 'medium'), 2.0)
        
        # Add cost based on response time
        time_cost = response_time * 0.001  # $0.001 per second
        
        return base_cost * complexity_multiplier + time_cost

if __name__ == "__main__":
    # Example usage
    async def example_usage():
        # Initialize monitoring
        monitoring = AgentOpsMonitoring()
        
        # Track a sample task
        task_id = await monitoring.track_agent_task(
            "content-creator-001",
            "content_generation",
            {"type": "blog_post", "topic": "AI automation", "length": "medium"}
        )
        
        # Simulate task completion
        await monitoring.track_task_completion(
            task_id,
            "content-creator-001",
            {
                "success": True,
                "response_time": 2.5,
                "data": {"words": 500, "quality_score": 0.9}
            },
            cost=0.05
        )
        
        # Generate report
        report = await monitoring.generate_performance_report()
        print(json.dumps(report, indent=2))
        
        # Close session
        await monitoring.close_session()
    
    # Run example
    asyncio.run(example_usage())