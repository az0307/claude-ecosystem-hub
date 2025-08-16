"""
AutoBoros.ai - Advanced Message Bus
High-performance communication system with intelligent routing and orchestration support
"""

import asyncio
import json
import logging
import uuid
import time
from typing import Dict, List, Optional, Any, Callable, AsyncIterator, Union
from datetime import datetime, timedelta
from dataclasses import dataclass, field, asdict
from enum import Enum
import redis.asyncio as redis
from collections import defaultdict, deque
import hashlib

logger = logging.getLogger(__name__)

class MessageType(Enum):
    TASK = "task"
    RESPONSE = "response"
    CONTEXT_SHARE = "context_share"
    WORKFLOW_CONTROL = "workflow_control"
    AGENT_REGISTRATION = "agent_registration"
    HEARTBEAT = "heartbeat"
    SUBAGENT_SPAWN = "subagent_spawn"
    BROADCAST = "broadcast"
    SYSTEM_UPDATE = "system_update"
    ERROR = "error"

class MessagePriority(Enum):
    LOW = 1
    NORMAL = 5
    HIGH = 8
    CRITICAL = 10

class RoutingStrategy(Enum):
    DIRECT = "direct"
    BROADCAST = "broadcast"
    LOAD_BALANCED = "load_balanced"
    HIERARCHY_UP = "hierarchy_up"
    HIERARCHY_DOWN = "hierarchy_down"
    CAPABILITY_BASED = "capability_based"
    ROUND_ROBIN = "round_robin"

@dataclass
class Message:
    id: str
    type: MessageType
    timestamp: datetime
    content: Dict[str, Any] = field(default_factory=dict)
    from_agent: Optional[str] = None
    to_agent: Optional[str] = None
    to_agents: List[str] = field(default_factory=list)
    workflow_id: Optional[str] = None
    priority: MessagePriority = MessagePriority.NORMAL
    routing_strategy: RoutingStrategy = RoutingStrategy.DIRECT
    correlation_id: Optional[str] = None
    ttl_seconds: Optional[int] = 3600
    retry_count: int = 0
    max_retries: int = 3
    metadata: Dict[str, Any] = field(default_factory=dict)
    requires_acknowledgment: bool = False
    stream_id: Optional[str] = None
    trace_id: Optional[str] = None

@dataclass
class Agent:
    id: str
    name: str
    capabilities: List[str]
    role: str = "main"
    department: str = "general"
    parent_agent: Optional[str] = None
    subagents: List[str] = field(default_factory=list)
    status: str = "active"
    last_heartbeat: datetime = field(default_factory=datetime.utcnow)
    load_score: float = 0.0
    queue_size: int = 0
    performance_metrics: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

class AutoBorosMessageBus:
    """
    Advanced Message Bus for AutoBoros.ai
    
    Features:
    - Intelligent message routing with multiple strategies
    - Priority-based queuing and processing
    - Circuit breaker patterns for resilience
    - Real-time monitoring and health checks
    - Workflow coordination and barriers
    - Agent hierarchy support
    """
    
    def __init__(self, redis_url: str = "redis://localhost:6379", config: Dict[str, Any] = None):
        self.config = config or {}
        self.redis_url = redis_url
        self.redis_client: Optional[redis.Redis] = None
        self.redis_available = False
        
        # Agent management
        self.agents: Dict[str, Agent] = {}
        self.agent_queues: Dict[str, str] = {}  # agent_id -> queue_name
        self.capability_index: Dict[str, List[str]] = defaultdict(list)
        self.department_index: Dict[str, List[str]] = defaultdict(list)
        
        # Routing and load balancing
        self.routing_table: Dict[str, RoutingStrategy] = {}
        self.load_balancer = MessageBusLoadBalancer()
        self.circuit_breakers: Dict[str, CircuitBreaker] = {}
        
        # Message processing
        self.message_processors: Dict[MessageType, List[Callable]] = defaultdict(list)
        self.message_interceptors: List[Callable] = []
        self.message_history: deque = deque(maxlen=1000)
        
        # Workflow coordination
        self.active_workflows: Dict[str, Dict[str, Any]] = {}
        self.workflow_barriers: Dict[str, asyncio.Event] = {}
        
        # Monitoring and metrics
        self.metrics = MessageBusMetrics()
        self.health_monitor = HealthMonitor(self)
        
        # Round-robin state
        self.round_robin_state: Dict[str, int] = defaultdict(int)
        
        # System state
        self.is_running = False
        self.background_tasks: List[asyncio.Task] = []
        self.startup_time = datetime.utcnow()
        
    async def initialize(self):
        """Initialize the message bus"""
        try:
            # Try to connect to Redis, fall back to in-memory if not available
            try:
                self.redis_client = redis.from_url(self.redis_url, decode_responses=True)
                await self.redis_client.ping()
                self.redis_available = True
                logger.info(f"Connected to Redis at {self.redis_url}")
            except Exception as redis_error:
                logger.warning(f"Redis not available ({redis_error}), using in-memory mode")
                self.redis_available = False
                self.redis_client = None
                # Initialize fallback data structures
                self._init_fallback_storage()
            
            # Initialize message processors
            await self._setup_message_processors()
            
            # Start background services
            self.is_running = True
            self.background_tasks = [
                asyncio.create_task(self._heartbeat_monitor()),
                asyncio.create_task(self._message_cleanup()),
                asyncio.create_task(self._metrics_collector()),
                asyncio.create_task(self._health_checker()),
                asyncio.create_task(self._circuit_breaker_monitor())
            ]
            
            logger.info("AutoBoros Message Bus initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize message bus: {e}")
            raise
    
    def _init_fallback_storage(self):
        """Initialize in-memory fallback storage when Redis is not available"""
        self._fallback_hashes = {}
        self._fallback_queues = defaultdict(list)
        self._fallback_sets = defaultdict(set)
    
    async def _redis_hset(self, key: str, field: str = None, value: Any = None, mapping: Dict = None):
        """Redis hset with fallback to in-memory"""
        if self.redis_available and self.redis_client:
            if mapping:
                return await self.redis_client.hset(key, mapping=mapping)
            else:
                return await self.redis_client.hset(key, field, value)
        else:
            # Fallback to in-memory storage
            if key not in self._fallback_hashes:
                self._fallback_hashes[key] = {}
            
            if mapping:
                self._fallback_hashes[key].update(mapping)
            else:
                self._fallback_hashes[key][field] = value
            return 1
    
    async def _redis_llen(self, key: str) -> int:
        """Redis llen with fallback to in-memory"""
        if self.redis_available and self.redis_client:
            return await self.redis_client.llen(key)
        else:
            return len(self._fallback_queues.get(key, []))
    
    async def _redis_expire(self, key: str, seconds: int):
        """Redis expire with fallback to no-op"""
        if self.redis_available and self.redis_client:
            return await self.redis_client.expire(key, seconds)
        else:
            # In fallback mode, we don't need TTL since it's in memory
            return True
    
    async def _redis_hgetall(self, key: str) -> Dict:
        """Redis hgetall with fallback to in-memory"""
        if self.redis_available and self.redis_client:
            return await self.redis_client.hgetall(key)
        else:
            return self._fallback_hashes.get(key, {})
    
    async def _redis_lpush(self, key: str, value: Any):
        """Redis lpush with fallback to in-memory"""
        if self.redis_available and self.redis_client:
            return await self.redis_client.lpush(key, value)
        else:
            self._fallback_queues[key].insert(0, value)
            return len(self._fallback_queues[key])
    
    async def _redis_rpush(self, key: str, value: Any):
        """Redis rpush with fallback to in-memory"""
        if self.redis_available and self.redis_client:
            return await self.redis_client.rpush(key, value)
        else:
            self._fallback_queues[key].append(value)
            return len(self._fallback_queues[key])
    
    async def _redis_close(self):
        """Redis close with fallback to no-op"""
        if self.redis_available and self.redis_client:
            return await self.redis_client.close()
        else:
            return True
    
    async def register_agent(self, agent_config: Dict[str, Any]) -> str:
        """Register an agent with the message bus"""
        agent_id = agent_config.get("id", str(uuid.uuid4()))
        
        agent = Agent(
            id=agent_id,
            name=agent_config["name"],
            capabilities=agent_config.get("capabilities", []),
            role=agent_config.get("role", "main"),
            department=agent_config.get("department", "general"),
            parent_agent=agent_config.get("parent_agent"),
            metadata=agent_config.get("metadata", {})
        )
        
        # Register agent
        self.agents[agent_id] = agent
        
        # Create agent queue
        queue_name = f"agent:{agent_id}"
        self.agent_queues[agent_id] = queue_name
        
        # Update indices
        for capability in agent.capabilities:
            self.capability_index[capability].append(agent_id)
        
        self.department_index[agent.department].append(agent_id)
        
        # Handle hierarchy relationships
        if agent.parent_agent and agent.parent_agent in self.agents:
            self.agents[agent.parent_agent].subagents.append(agent_id)
        
        # Initialize circuit breaker
        self.circuit_breakers[agent_id] = CircuitBreaker(agent_id)
        
        # Send registration confirmation
        await self._send_registration_confirmation(agent_id)
        
        logger.info(f"Registered agent: {agent.name} ({agent_id}) in department: {agent.department}")
        return agent_id
    
    async def send_message(self, message_data: Dict[str, Any]) -> str:
        """Send a message through the bus"""
        # Create message object
        message = self._create_message(message_data)
        
        # Validate message
        await self._validate_message(message)
        
        # Apply interceptors
        for interceptor in self.message_interceptors:
            message = await interceptor(message)
        
        # Store message for audit
        await self._store_message(message)
        
        # Route message
        await self._route_message(message)
        
        # Update metrics
        self.metrics.record_message_sent(message)
        
        # Add to history
        self._add_to_history(message)
        
        return message.id
    
    async def send_and_wait(self, message_data: Dict[str, Any], timeout: float = 30.0) -> Dict[str, Any]:
        """Send message and wait for response"""
        # Add correlation ID for response tracking
        correlation_id = str(uuid.uuid4())
        message_data["correlation_id"] = correlation_id
        message_data["requires_acknowledgment"] = True
        
        message_id = await self.send_message(message_data)
        
        # Set up response listener
        response_channel = f"response:{correlation_id}"
        
        try:
            response = await asyncio.wait_for(
                self._wait_for_response(response_channel),
                timeout=timeout
            )
            return response
            
        except asyncio.TimeoutError:
            logger.warning(f"Timeout waiting for response to message {message_id}")
            self.metrics.record_timeout(message_id)
            raise
    
    async def broadcast_message(self, message_data: Dict[str, Any], target_filter: Dict[str, Any] = None) -> List[str]:
        """Broadcast message to multiple agents with optional filtering"""
        message_data["routing_strategy"] = RoutingStrategy.BROADCAST.value
        
        # Determine target agents based on filter
        target_agents = await self._get_filtered_agents(target_filter or {})
        message_data["to_agents"] = target_agents
        
        message_id = await self.send_message(message_data)
        return target_agents
    
    async def send_to_capability(self, capability: str, message_data: Dict[str, Any], strategy: str = "load_balanced") -> str:
        """Send message to agents with specific capability"""
        available_agents = await self._get_agents_by_capability(capability, available_only=True)
        
        if not available_agents:
            raise ValueError(f"No available agents with capability: {capability}")
        
        if strategy == "load_balanced":
            target_agent = await self.load_balancer.select_agent(available_agents, self.agents)
            message_data["to_agent"] = target_agent
            message_data["routing_strategy"] = RoutingStrategy.LOAD_BALANCED.value
        elif strategy == "broadcast":
            message_data["to_agents"] = available_agents
            message_data["routing_strategy"] = RoutingStrategy.BROADCAST.value
        elif strategy == "round_robin":
            target_agent = self._get_round_robin_agent(capability, available_agents)
            message_data["to_agent"] = target_agent
            message_data["routing_strategy"] = RoutingStrategy.ROUND_ROBIN.value
        else:
            raise ValueError(f"Unknown routing strategy: {strategy}")
        
        message_data["content"]["capability"] = capability
        return await self.send_message(message_data)
    
    async def create_workflow_barrier(self, workflow_id: str, participant_agents: List[str], barrier_name: str = None) -> str:
        """Create a synchronization barrier for workflow coordination"""
        barrier_id = f"barrier:{workflow_id}:{barrier_name or str(uuid.uuid4())}"
        
        # Create barrier event
        self.workflow_barriers[barrier_id] = asyncio.Event()
        
        # Store barrier info in Redis
        barrier_info = {
            "id": barrier_id,
            "workflow_id": workflow_id,
            "participants": json.dumps(participant_agents),
            "arrived": "[]",
            "created_at": datetime.utcnow().isoformat(),
            "barrier_name": barrier_name or "unnamed"
        }
        
        await self._redis_hset(f"barrier:{barrier_id}", mapping=barrier_info)
        await self._redis_expire(f"barrier:{barrier_id}", 3600)  # 1 hour TTL
        
        # Notify participants
        barrier_msg = {
            "type": MessageType.WORKFLOW_CONTROL.value,
            "content": {
                "action": "barrier_created",
                "barrier_id": barrier_id,
                "participants": participant_agents,
                "workflow_id": workflow_id
            },
            "to_agents": participant_agents,
            "workflow_id": workflow_id
        }
        
        await self.send_message(barrier_msg)
        
        logger.info(f"Created workflow barrier {barrier_id} for {len(participant_agents)} agents")
        return barrier_id
    
    async def wait_for_barrier(self, barrier_id: str, agent_id: str, timeout: float = 60.0) -> bool:
        """Wait for all participants to reach a workflow barrier"""
        try:
            # Register arrival
            await self._redis_hset(f"barrier:{barrier_id}", f"arrived:{agent_id}", datetime.utcnow().isoformat())
            
            # Check if all participants have arrived
            barrier_data = await self._redis_hgetall(f"barrier:{barrier_id}")
            if not barrier_data:
                logger.warning(f"Barrier {barrier_id} not found")
                return False
            
            participants = json.loads(barrier_data.get("participants", "[]"))
            arrived_keys = [k for k in barrier_data.keys() if k.startswith("arrived:")]
            
            if len(arrived_keys) >= len(participants):
                # All participants arrived, release barrier
                if barrier_id in self.workflow_barriers:
                    self.workflow_barriers[barrier_id].set()
                
                # Notify all participants
                release_msg = {
                    "type": MessageType.WORKFLOW_CONTROL.value,
                    "content": {
                        "action": "barrier_released",
                        "barrier_id": barrier_id,
                        "all_participants_arrived": True
                    },
                    "to_agents": participants
                }
                
                await self.send_message(release_msg)
                return True
            else:
                # Wait for barrier
                if barrier_id in self.workflow_barriers:
                    await asyncio.wait_for(self.workflow_barriers[barrier_id].wait(), timeout=timeout)
                    return True
                
        except asyncio.TimeoutError:
            logger.warning(f"Timeout waiting for barrier {barrier_id}")
            return False
        except Exception as e:
            logger.error(f"Error waiting for barrier {barrier_id}: {e}")
            return False
        
        return False
    
    async def get_agent_queue_size(self, agent_id: str) -> int:
        """Get the current queue size for an agent"""
        if agent_id not in self.agent_queues:
            return 0
        
        queue_name = self.agent_queues[agent_id]
        high_queue_size = await self._redis_llen(f"{queue_name}:high")
        normal_queue_size = await self._redis_llen(f"{queue_name}:normal")
        return high_queue_size + normal_queue_size
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        uptime = datetime.utcnow() - self.startup_time
        
        agent_stats = {
            "total": len(self.agents),
            "active": len([a for a in self.agents.values() if a.status == "active"]),
            "busy": len([a for a in self.agents.values() if a.status == "busy"]),
            "inactive": len([a for a in self.agents.values() if a.status == "inactive"])
        }
        
        # Circuit breaker stats
        circuit_breaker_stats = {
            "open": len([cb for cb in self.circuit_breakers.values() if cb.state == "open"]),
            "closed": len([cb for cb in self.circuit_breakers.values() if cb.state == "closed"]),
            "half_open": len([cb for cb in self.circuit_breakers.values() if cb.state == "half_open"])
        }
        
        return {
            "message_bus": {
                "status": "running" if self.is_running else "stopped",
                "uptime_seconds": uptime.total_seconds(),
                "redis_connected": bool(self.redis_client),
                "background_tasks": len(self.background_tasks)
            },
            "agents": agent_stats,
            "capabilities": {
                "total_types": len(self.capability_index),
                "agents_per_capability": {
                    cap: len(agents) for cap, agents in self.capability_index.items()
                }
            },
            "departments": {
                "total": len(self.department_index),
                "agents_per_department": {
                    dept: len(agents) for dept, agents in self.department_index.items()
                }
            },
            "circuit_breakers": circuit_breaker_stats,
            "workflows": {
                "active_barriers": len(self.workflow_barriers),
                "active_workflows": len(self.active_workflows)
            },
            "metrics": self.metrics.get_summary(),
            "health": self.health_monitor.get_status()
        }
    
    # Private helper methods
    
    def _create_message(self, message_data: Dict[str, Any]) -> Message:
        """Create a Message object from dictionary data"""
        return Message(
            id=message_data.get("id", str(uuid.uuid4())),
            type=MessageType(message_data.get("type", MessageType.TASK.value)),
            timestamp=datetime.utcnow(),
            content=message_data.get("content", {}),
            from_agent=message_data.get("from_agent"),
            to_agent=message_data.get("to_agent"),
            to_agents=message_data.get("to_agents", []),
            workflow_id=message_data.get("workflow_id"),
            priority=MessagePriority(message_data.get("priority", MessagePriority.NORMAL.value)),
            routing_strategy=RoutingStrategy(message_data.get("routing_strategy", RoutingStrategy.DIRECT.value)),
            correlation_id=message_data.get("correlation_id"),
            ttl_seconds=message_data.get("ttl_seconds", 3600),
            requires_acknowledgment=message_data.get("requires_acknowledgment", False),
            stream_id=message_data.get("stream_id"),
            trace_id=message_data.get("trace_id", str(uuid.uuid4())),
            metadata=message_data.get("metadata", {})
        )
    
    async def _validate_message(self, message: Message):
        """Validate message before processing"""
        if message.routing_strategy == RoutingStrategy.DIRECT and not message.to_agent:
            raise ValueError("Direct routing requires to_agent")
        
        if message.routing_strategy in [RoutingStrategy.BROADCAST, RoutingStrategy.HIERARCHY_DOWN] and not message.to_agents:
            raise ValueError(f"{message.routing_strategy.value} routing requires to_agents")
        
        # Validate agents exist
        if message.from_agent and message.from_agent not in self.agents:
            logger.warning(f"Unknown from_agent: {message.from_agent}")
        
        if message.to_agent and message.to_agent not in self.agents:
            raise ValueError(f"Unknown to_agent: {message.to_agent}")
    
    async def _store_message(self, message: Message):
        """Store message for audit and retrieval"""
        message_key = f"message:{message.id}"
        ttl = message.ttl_seconds or 3600
        
        message_data = {
            "id": message.id,
            "type": message.type.value,
            "timestamp": message.timestamp.isoformat(),
            "content": json.dumps(message.content),
            "from_agent": message.from_agent or "",
            "to_agent": message.to_agent or "",
            "to_agents": json.dumps(message.to_agents),
            "workflow_id": message.workflow_id or "",
            "priority": message.priority.value,
            "routing_strategy": message.routing_strategy.value,
            "correlation_id": message.correlation_id or "",
            "trace_id": message.trace_id or "",
            "metadata": json.dumps(message.metadata)
        }
        
        await self._redis_hset(message_key, mapping=message_data)
        await self._redis_expire(message_key, ttl)
    
    async def _route_message(self, message: Message):
        """Route message based on routing strategy"""
        routing_map = {
            RoutingStrategy.DIRECT: self._route_direct,
            RoutingStrategy.BROADCAST: self._route_broadcast,
            RoutingStrategy.LOAD_BALANCED: self._route_load_balanced,
            RoutingStrategy.CAPABILITY_BASED: self._route_capability_based,
            RoutingStrategy.ROUND_ROBIN: self._route_round_robin,
            RoutingStrategy.HIERARCHY_UP: self._route_hierarchy_up,
            RoutingStrategy.HIERARCHY_DOWN: self._route_hierarchy_down
        }
        
        router = routing_map.get(message.routing_strategy)
        if router:
            await router(message)
        else:
            logger.warning(f"Unknown routing strategy: {message.routing_strategy}")
    
    async def _route_direct(self, message: Message):
        """Route message directly to specific agent"""
        if not message.to_agent:
            raise ValueError("Direct routing requires to_agent")
        
        # Check circuit breaker
        circuit_breaker = self.circuit_breakers.get(message.to_agent)
        if circuit_breaker and not await circuit_breaker.can_execute():
            raise Exception(f"Circuit breaker open for agent {message.to_agent}")
        
        queue_name = self.agent_queues.get(message.to_agent)
        if not queue_name:
            raise ValueError(f"No queue found for agent: {message.to_agent}")
        
        await self._enqueue_message(queue_name, message)
    
    async def _route_broadcast(self, message: Message):
        """Broadcast message to multiple agents"""
        successful_deliveries = 0
        failed_deliveries = 0
        
        for agent_id in message.to_agents:
            try:
                circuit_breaker = self.circuit_breakers.get(agent_id)
                if circuit_breaker and not await circuit_breaker.can_execute():
                    logger.warning(f"Skipping agent {agent_id} due to open circuit breaker")
                    failed_deliveries += 1
                    continue
                
                queue_name = self.agent_queues.get(agent_id)
                if queue_name:
                    await self._enqueue_message(queue_name, message)
                    successful_deliveries += 1
                else:
                    failed_deliveries += 1
            except Exception as e:
                logger.error(f"Failed to deliver broadcast message to {agent_id}: {e}")
                failed_deliveries += 1
        
        logger.info(f"Broadcast completed: {successful_deliveries} successful, {failed_deliveries} failed")
    
    async def _route_load_balanced(self, message: Message):
        """Route message using load balancing"""
        capability = message.content.get("capability")
        if not capability:
            raise ValueError("Load balanced routing requires capability in message content")
        
        available_agents = await self._get_agents_by_capability(capability, available_only=True)
        if not available_agents:
            raise ValueError(f"No available agents for capability: {capability}")
        
        best_agent = await self.load_balancer.select_agent(available_agents, self.agents)
        message.to_agent = best_agent
        await self._route_direct(message)
    
    async def _route_capability_based(self, message: Message):
        """Route based on required capability"""
        capability = message.content.get("capability")
        if not capability:
            raise ValueError("Capability-based routing requires capability in message content")
        
        available_agents = await self._get_agents_by_capability(capability, available_only=True)
        if not available_agents:
            raise ValueError(f"No available agents for capability: {capability}")
        
        # Use round-robin selection for capability-based routing
        selected_agent = self._get_round_robin_agent(capability, available_agents)
        message.to_agent = selected_agent
        await self._route_direct(message)
    
    async def _route_round_robin(self, message: Message):
        """Route using round-robin selection"""
        capability = message.content.get("capability")
        if not capability:
            raise ValueError("Round-robin routing requires capability in message content")
        
        available_agents = await self._get_agents_by_capability(capability, available_only=True)
        if not available_agents:
            raise ValueError(f"No available agents for capability: {capability}")
        
        selected_agent = self._get_round_robin_agent(capability, available_agents)
        message.to_agent = selected_agent
        await self._route_direct(message)
    
    def _get_round_robin_agent(self, capability: str, available_agents: List[str]) -> str:
        """Get next agent using round-robin selection"""
        current_index = self.round_robin_state[capability]
        selected_agent = available_agents[current_index % len(available_agents)]
        self.round_robin_state[capability] = (current_index + 1) % len(available_agents)
        return selected_agent
    
    async def _route_hierarchy_up(self, message: Message):
        """Route message up the hierarchy"""
        if not message.from_agent:
            raise ValueError("Hierarchy routing requires from_agent")
        
        agent = self.agents.get(message.from_agent)
        if not agent or not agent.parent_agent:
            raise ValueError("Agent has no parent for hierarchy routing")
        
        message.to_agent = agent.parent_agent
        await self._route_direct(message)
    
    async def _route_hierarchy_down(self, message: Message):
        """Route message down the hierarchy"""
        if not message.from_agent:
            raise ValueError("Hierarchy routing requires from_agent")
        
        agent = self.agents.get(message.from_agent)
        if not agent or not agent.subagents:
            logger.info(f"Agent {message.from_agent} has no subagents")
            return
        
        message.to_agents = agent.subagents
        await self._route_broadcast(message)
    
    async def _enqueue_message(self, queue_name: str, message: Message):
        """Enqueue message with priority handling"""
        message_data = json.dumps({
            "id": message.id,
            "type": message.type.value,
            "timestamp": message.timestamp.isoformat(),
            "content": message.content,
            "from_agent": message.from_agent,
            "priority": message.priority.value,
            "correlation_id": message.correlation_id,
            "stream_id": message.stream_id,
            "trace_id": message.trace_id,
            "metadata": message.metadata,
            "workflow_id": message.workflow_id
        })
        
        # Use priority queues
        if message.priority.value >= MessagePriority.HIGH.value:
            await self._redis_lpush(f"{queue_name}:high", message_data)
        else:
            await self._redis_rpush(f"{queue_name}:normal", message_data)
    
    async def _get_filtered_agents(self, filter_criteria: Dict[str, Any]) -> List[str]:
        """Get agents matching filter criteria"""
        candidates = list(self.agents.keys())
        
        if "capability" in filter_criteria:
            capability_agents = self.capability_index.get(filter_criteria["capability"], [])
            candidates = [a for a in candidates if a in capability_agents]
        
        if "department" in filter_criteria:
            department_agents = self.department_index.get(filter_criteria["department"], [])
            candidates = [a for a in candidates if a in department_agents]
        
        if "role" in filter_criteria:
            role = filter_criteria["role"]
            candidates = [a for a in candidates if self.agents[a].role == role]
        
        if "status" in filter_criteria:
            status = filter_criteria["status"]
            candidates = [a for a in candidates if self.agents[a].status == status]
        
        return candidates
    
    async def _get_agents_by_capability(self, capability: str, available_only: bool = True) -> List[str]:
        """Get agents that have a specific capability"""
        agent_ids = self.capability_index.get(capability, [])
        
        if available_only:
            available_agents = []
            for agent_id in agent_ids:
                agent = self.agents.get(agent_id)
                circuit_breaker = self.circuit_breakers.get(agent_id)
                
                if (agent and agent.status == "active" and
                    circuit_breaker and circuit_breaker.state != "open"):
                    available_agents.append(agent_id)
            
            return available_agents
        
        return agent_ids
    
    async def _send_registration_confirmation(self, agent_id: str):
        """Send registration confirmation to agent"""
        confirmation_msg = Message(
            id=str(uuid.uuid4()),
            type=MessageType.AGENT_REGISTRATION,
            timestamp=datetime.utcnow(),
            content={
                "status": "registered",
                "agent_id": agent_id,
                "capabilities": self.agents[agent_id].capabilities,
                "queue_name": self.agent_queues[agent_id]
            },
            to_agent=agent_id
        )
        
        await self._store_message(confirmation_msg)
    
    def _add_to_history(self, message: Message):
        """Add message to history for monitoring"""
        self.message_history.append({
            "id": message.id,
            "type": message.type.value,
            "timestamp": message.timestamp.isoformat(),
            "from": message.from_agent,
            "to": message.to_agent,
            "routing_strategy": message.routing_strategy.value,
            "priority": message.priority.value
        })
    
    async def _wait_for_response(self, response_channel: str) -> Dict[str, Any]:
        """Wait for response on a specific channel"""
        if self.redis_available and self.redis_client:
            pubsub = self.redis_client.pubsub()
            await pubsub.subscribe(response_channel)
            
            try:
                async for message in pubsub.listen():
                    if message["type"] == "message":
                        return json.loads(message["data"])
            finally:
                await pubsub.unsubscribe(response_channel)
                await pubsub.close()
        else:
            # In fallback mode, return empty response after short delay
            await asyncio.sleep(0.1)
            return {}
    
    async def _setup_message_processors(self):
        """Setup default message processors"""
        # Add default processors for system messages
        self.message_processors[MessageType.HEARTBEAT].append(self._process_heartbeat)
        self.message_processors[MessageType.SYSTEM_UPDATE].append(self._process_system_update)
    
    async def _process_heartbeat(self, message: Message):
        """Process heartbeat messages"""
        agent_id = message.from_agent
        if agent_id and agent_id in self.agents:
            self.agents[agent_id].last_heartbeat = datetime.utcnow()
            self.agents[agent_id].status = "active"
    
    async def _process_system_update(self, message: Message):
        """Process system update messages"""
        update_type = message.content.get("update_type")
        if update_type == "agent_status":
            agent_id = message.content.get("agent_id")
            new_status = message.content.get("status")
            if agent_id in self.agents:
                self.agents[agent_id].status = new_status
    
    # Background service methods
    
    async def _heartbeat_monitor(self):
        """Monitor agent heartbeats"""
        while self.is_running:
            try:
                current_time = datetime.utcnow()
                heartbeat_timeout = timedelta(seconds=60)
                
                for agent_id, agent in self.agents.items():
                    if current_time - agent.last_heartbeat > heartbeat_timeout:
                        if agent.status != "inactive":
                            agent.status = "inactive"
                            logger.warning(f"Agent {agent_id} marked as inactive due to missing heartbeat")
                
                await asyncio.sleep(30)  # Check every 30 seconds
                
            except Exception as e:
                logger.error(f"Error in heartbeat monitor: {e}")
                await asyncio.sleep(5)
    
    async def _message_cleanup(self):
        """Clean up expired messages and queues"""
        while self.is_running:
            try:
                # Cleanup logic would go here
                # For now, we rely on Redis TTL
                await asyncio.sleep(300)  # Clean every 5 minutes
                
            except Exception as e:
                logger.error(f"Error in message cleanup: {e}")
                await asyncio.sleep(60)
    
    async def _metrics_collector(self):
        """Collect and update metrics"""
        while self.is_running:
            try:
                # Update agent queue sizes and load scores
                for agent_id, queue_name in self.agent_queues.items():
                    high_queue_size = await self._redis_llen(f"{queue_name}:high")
                    normal_queue_size = await self._redis_llen(f"{queue_name}:normal")
                    total_size = high_queue_size + normal_queue_size
                    
                    if agent_id in self.agents:
                        self.agents[agent_id].queue_size = total_size
                        self.agents[agent_id].load_score = self.load_balancer.calculate_load_score(
                            self.agents[agent_id]
                        )
                
                await asyncio.sleep(10)  # Update every 10 seconds
                
            except Exception as e:
                logger.error(f"Error in metrics collector: {e}")
                await asyncio.sleep(30)
    
    async def _health_checker(self):
        """Perform periodic health checks"""
        while self.is_running:
            try:
                await self.health_monitor.perform_health_check()
                await asyncio.sleep(60)  # Health check every minute
                
            except Exception as e:
                logger.error(f"Error in health checker: {e}")
                await asyncio.sleep(60)
    
    async def _circuit_breaker_monitor(self):
        """Monitor and reset circuit breakers"""
        while self.is_running:
            try:
                for agent_id, circuit_breaker in self.circuit_breakers.items():
                    await circuit_breaker.check_and_update_state()
                
                await asyncio.sleep(30)  # Check every 30 seconds
                
            except Exception as e:
                logger.error(f"Error in circuit breaker monitor: {e}")
                await asyncio.sleep(30)
    
    async def shutdown(self):
        """Shutdown the message bus gracefully"""
        logger.info("Shutting down AutoBoros Message Bus...")
        
        self.is_running = False
        
        # Cancel background tasks
        for task in self.background_tasks:
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass
        
        # Close Redis connection
        if self.redis_client:
            await self._redis_close()
        
        logger.info("Message bus shutdown complete")

class MessageBusLoadBalancer:
    """Load balancer for optimal agent selection"""
    
    def __init__(self):
        self.selection_history = deque(maxlen=100)
    
    async def select_agent(self, agent_ids: List[str], agents: Dict[str, Agent]) -> str:
        """Select the best agent based on load and performance"""
        if not agent_ids:
            raise ValueError("No agents available")
        
        best_agent = None
        best_score = float('inf')  # Lower score is better
        
        for agent_id in agent_ids:
            agent = agents.get(agent_id)
            if not agent:
                continue
            
            score = self.calculate_load_score(agent)
            
            if score < best_score:
                best_score = score
                best_agent = agent_id
        
        if best_agent:
            self.selection_history.append({
                "agent_id": best_agent,
                "timestamp": datetime.utcnow(),
                "score": best_score
            })
        
        return best_agent or agent_ids[0]
    
    def calculate_load_score(self, agent: Agent) -> float:
        """Calculate load score for an agent (lower is better)"""
        score = 0.0
        
        # Queue size factor (higher queue = higher score)
        score += agent.queue_size * 2.0
        
        # Status factor
        if agent.status != "active":
            score += 100.0
        
        # Heartbeat freshness
        time_since_heartbeat = (datetime.utcnow() - agent.last_heartbeat).total_seconds()
        score += min(time_since_heartbeat / 10.0, 50.0)  # Cap at 50
        
        # Performance metrics
        if agent.performance_metrics:
            # Prefer agents with better success rates (lower score for higher success rate)
            success_rate = agent.performance_metrics.get("success_rate", 0.5)
            score += (1.0 - success_rate) * 20.0
            
            # Prefer faster agents (lower score for faster execution)
            avg_execution_time = agent.performance_metrics.get("average_execution_time", 30.0)
            score += min(avg_execution_time / 5.0, 20.0)  # Cap at 20
        
        return score

class CircuitBreaker:
    """Circuit breaker for agent protection"""
    
    def __init__(self, agent_id: str, failure_threshold: int = 5, timeout: int = 60, success_threshold: int = 3):
        self.agent_id = agent_id
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.success_threshold = success_threshold
        self.failure_count = 0
        self.success_count = 0
        self.last_failure = None
        self.last_success = None
        self.state = "closed"  # closed, open, half_open
        self.state_changes = []
    
    async def can_execute(self) -> bool:
        """Check if agent can execute requests"""
        if self.state == "closed":
            return True
        
        if self.state == "open":
            if self.last_failure and (datetime.utcnow() - self.last_failure).total_seconds() > self.timeout:
                self.state = "half_open"
                self.success_count = 0
                self._log_state_change("half_open")
                return True
            return False
        
        # half_open state - allow limited requests
        return True
    
    async def record_success(self):
        """Record successful execution"""
        self.last_success = datetime.utcnow()
        
        if self.state == "half_open":
            self.success_count += 1
            if self.success_count >= self.success_threshold:
                self.state = "closed"
                self.failure_count = 0
                self._log_state_change("closed")
        elif self.state == "closed":
            # Gradually decrease failure count on success
            self.failure_count = max(0, self.failure_count - 1)
    
    async def record_failure(self):
        """Record failed execution"""
        self.failure_count += 1
        self.last_failure = datetime.utcnow()
        
        if self.state == "half_open":
            # Go back to open on any failure during half_open
            self.state = "open"
            self._log_state_change("open")
        elif self.state == "closed" and self.failure_count >= self.failure_threshold:
            self.state = "open"
            self._log_state_change("open")
    
    async def check_and_update_state(self):
        """Periodic state check and update"""
        if self.state == "open" and self.last_failure:
            if (datetime.utcnow() - self.last_failure).total_seconds() > self.timeout:
                self.state = "half_open"
                self.success_count = 0
                self._log_state_change("half_open")
    
    def _log_state_change(self, new_state: str):
        """Log state changes for monitoring"""
        self.state_changes.append({
            "timestamp": datetime.utcnow(),
            "from_state": self.state,
            "to_state": new_state,
            "failure_count": self.failure_count,
            "success_count": self.success_count
        })
        
        logger.info(f"Circuit breaker for agent {self.agent_id} changed to {new_state}")

class MessageBusMetrics:
    """Metrics collection for message bus"""
    
    def __init__(self):
        self.metrics = {
            "total_messages_sent": 0,
            "total_messages_processed": 0,
            "messages_by_type": defaultdict(int),
            "messages_by_priority": defaultdict(int),
            "routing_strategy_usage": defaultdict(int),
            "error_count": 0,
            "timeout_count": 0,
            "circuit_breaker_trips": 0,
            "average_processing_time": 0.0,
            "peak_queue_size": 0,
            "throughput_per_minute": 0.0
        }
        self.recent_messages = deque(maxlen=1000)
        self.start_time = datetime.utcnow()
    
    def record_message_sent(self, message: Message):
        """Record message sent metrics"""
        self.metrics["total_messages_sent"] += 1
        self.metrics["messages_by_type"][message.type.value] += 1
        self.metrics["messages_by_priority"][message.priority.value] += 1
        self.metrics["routing_strategy_usage"][message.routing_strategy.value] += 1
        
        self.recent_messages.append({
            "timestamp": message.timestamp,
            "type": message.type.value,
            "priority": message.priority.value
        })
        
        # Calculate throughput
        self._update_throughput()
    
    def record_error(self, error_type: str, details: str = ""):
        """Record error"""
        self.metrics["error_count"] += 1
        # Could add more detailed error tracking here
    
    def record_timeout(self, message_id: str):
        """Record timeout"""
        self.metrics["timeout_count"] += 1
    
    def record_circuit_breaker_trip(self, agent_id: str):
        """Record circuit breaker activation"""
        self.metrics["circuit_breaker_trips"] += 1
    
    def update_peak_queue_size(self, queue_size: int):
        """Update peak queue size"""
        if queue_size > self.metrics["peak_queue_size"]:
            self.metrics["peak_queue_size"] = queue_size
    
    def _update_throughput(self):
        """Update throughput metrics"""
        now = datetime.utcnow()
        one_minute_ago = now - timedelta(minutes=1)
        
        recent_count = len([
            msg for msg in self.recent_messages
            if msg["timestamp"] >= one_minute_ago
        ])
        
        self.metrics["throughput_per_minute"] = recent_count
    
    def get_summary(self) -> Dict[str, Any]:
        """Get metrics summary"""
        uptime = datetime.utcnow() - self.start_time
        
        return {
            "overview": {
                "total_messages_sent": self.metrics["total_messages_sent"],
                "total_messages_processed": self.metrics["total_messages_processed"],
                "error_count": self.metrics["error_count"],
                "timeout_count": self.metrics["timeout_count"],
                "circuit_breaker_trips": self.metrics["circuit_breaker_trips"],
                "uptime_seconds": uptime.total_seconds(),
                "throughput_per_minute": self.metrics["throughput_per_minute"]
            },
            "message_types": dict(self.metrics["messages_by_type"]),
            "priority_distribution": dict(self.metrics["messages_by_priority"]),
            "routing_strategies": dict(self.metrics["routing_strategy_usage"]),
            "performance": {
                "average_processing_time": self.metrics["average_processing_time"],
                "peak_queue_size": self.metrics["peak_queue_size"]
            }
        }

class HealthMonitor:
    """Health monitoring for message bus components"""
    
    def __init__(self, message_bus):
        self.message_bus = message_bus
        self.health_status = {
            "overall": "healthy",
            "redis_connection": "healthy",
            "agents": "healthy",
            "queues": "healthy",
            "circuit_breakers": "healthy"
        }
        self.last_check = datetime.utcnow()
    
    async def perform_health_check(self):
        """Perform comprehensive health check"""
        self.last_check = datetime.utcnow()
        
        # Check Redis connection
        if self.message_bus.redis_available and self.message_bus.redis_client:
            try:
                await self.message_bus.redis_client.ping()
                self.health_status["redis_connection"] = "healthy"
            except Exception as e:
                self.health_status["redis_connection"] = f"unhealthy: {e}"
        else:
            self.health_status["redis_connection"] = "in_memory_mode"
        
        # Check agents
        total_agents = len(self.message_bus.agents)
        if total_agents == 0:
            self.health_status["agents"] = "no_agents"
        else:
            inactive_agents = len([a for a in self.message_bus.agents.values() if a.status == "inactive"])
            inactive_ratio = inactive_agents / total_agents
            
            if inactive_ratio > 0.5:
                self.health_status["agents"] = f"degraded: {inactive_ratio:.1%} agents inactive"
            elif inactive_ratio > 0.2:
                self.health_status["agents"] = f"warning: {inactive_ratio:.1%} agents inactive"
            else:
                self.health_status["agents"] = "healthy"
        
        # Check queue sizes
        high_queue_agents = []
        for agent_id, agent in self.message_bus.agents.items():
            if agent.queue_size > 100:  # Threshold for high queue size
                high_queue_agents.append(agent_id)
        
        if len(high_queue_agents) > total_agents * 0.3:  # More than 30% have high queues
            self.health_status["queues"] = f"degraded: {len(high_queue_agents)} agents with high queue sizes"
        elif high_queue_agents:
            self.health_status["queues"] = f"warning: {len(high_queue_agents)} agents with high queue sizes"
        else:
            self.health_status["queues"] = "healthy"
        
        # Check circuit breakers
        open_breakers = len([cb for cb in self.message_bus.circuit_breakers.values() if cb.state == "open"])
        total_breakers = len(self.message_bus.circuit_breakers)
        
        if total_breakers > 0:
            open_ratio = open_breakers / total_breakers
            if open_ratio > 0.3:
                self.health_status["circuit_breakers"] = f"degraded: {open_ratio:.1%} circuit breakers open"
            elif open_ratio > 0.1:
                self.health_status["circuit_breakers"] = f"warning: {open_ratio:.1%} circuit breakers open"
            else:
                self.health_status["circuit_breakers"] = "healthy"
        
        # Overall status
        unhealthy_components = [
            k for k, v in self.health_status.items()
            if k != "overall" and not v.startswith("healthy")
        ]
        
        if not unhealthy_components:
            self.health_status["overall"] = "healthy"
        elif any("degraded" in self.health_status[comp] for comp in unhealthy_components):
            self.health_status["overall"] = "degraded"
        elif any("warning" in self.health_status[comp] for comp in unhealthy_components):
            self.health_status["overall"] = "warning"
        else:
            self.health_status["overall"] = "unhealthy"
    
    def get_status(self) -> Dict[str, Any]:
        """Get current health status"""
        return {
            **self.health_status,
            "last_check": self.last_check.isoformat(),
            "checks_enabled": True
        }