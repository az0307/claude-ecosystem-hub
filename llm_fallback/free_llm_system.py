"""
Free LLM Fallback System for Claude Code Ecosystem Hub
Automatic fallback to free/local LLMs when Claude reaches capacity limits
"""

import asyncio
import aiohttp
import json
import logging
import os
import time
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from enum import Enum
import sqlite3
from pathlib import Path

logger = logging.getLogger(__name__)

class LLMProvider(Enum):
    CLAUDE = "claude"
    OPENAI = "openai"
    OLLAMA = "ollama"
    HUGGINGFACE = "huggingface"
    GROQ = "groq"
    TOGETHER = "together"
    COHERE = "cohere"
    PERPLEXITY = "perplexity"

@dataclass
class LLMConfig:
    provider: LLMProvider
    model_name: str
    api_endpoint: str
    api_key: Optional[str]
    cost_per_token: float
    max_tokens: int
    rate_limit_rpm: int
    is_free: bool
    is_local: bool
    priority: int  # 1=highest, 10=lowest
    status: str = "available"  # available, rate_limited, down, capacity_exceeded
    last_used: Optional[datetime] = None
    error_count: int = 0

@dataclass
class LLMRequest:
    prompt: str
    max_tokens: int
    temperature: float
    system_prompt: Optional[str] = None
    user_id: Optional[str] = None
    request_id: str = None
    priority: int = 5  # 1=highest, 10=lowest

@dataclass
class LLMResponse:
    content: str
    provider: LLMProvider
    model: str
    tokens_used: int
    cost: float
    response_time: float
    success: bool
    error: Optional[str] = None

class FreeLLMFallbackSystem:
    """Comprehensive free LLM fallback system with intelligent routing"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path or "llm_fallback_config.json"
        self.db_path = "llm_usage.db"
        self.providers: Dict[LLMProvider, LLMConfig] = {}
        self.session: Optional[aiohttp.ClientSession] = None
        self.usage_stats: Dict[str, Any] = {}
        
        # Initialize providers
        self._init_default_providers()
        self._init_database()
        self._load_config()
        
    def _init_default_providers(self):
        """Initialize default LLM provider configurations"""
        
        # Free/Open Source Providers (Priority 1-3)
        self.providers[LLMProvider.OLLAMA] = LLMConfig(
            provider=LLMProvider.OLLAMA,
            model_name="llama3.1:8b",
            api_endpoint="http://localhost:11434",
            api_key=None,
            cost_per_token=0.0,
            max_tokens=8192,
            rate_limit_rpm=1000,
            is_free=True,
            is_local=True,
            priority=1
        )
        
        self.providers[LLMProvider.HUGGINGFACE] = LLMConfig(
            provider=LLMProvider.HUGGINGFACE,
            model_name="microsoft/DialoGPT-large",
            api_endpoint="https://api-inference.huggingface.co",
            api_key=os.getenv("HUGGINGFACE_API_KEY"),
            cost_per_token=0.0,
            max_tokens=4096,
            rate_limit_rpm=100,
            is_free=True,
            is_local=False,
            priority=2
        )
        
        # Low-cost providers (Priority 4-6)
        self.providers[LLMProvider.GROQ] = LLMConfig(
            provider=LLMProvider.GROQ,
            model_name="llama3-8b-8192",
            api_endpoint="https://api.groq.com/openai/v1",
            api_key=os.getenv("GROQ_API_KEY"),
            cost_per_token=0.00000005,  # Very low cost
            max_tokens=8192,
            rate_limit_rpm=30,
            is_free=False,
            is_local=False,
            priority=3
        )
        
        self.providers[LLMProvider.TOGETHER] = LLMConfig(
            provider=LLMProvider.TOGETHER,
            model_name="meta-llama/Llama-3-8b-chat-hf",
            api_endpoint="https://api.together.xyz/v1",
            api_key=os.getenv("TOGETHER_API_KEY"),
            cost_per_token=0.0000002,  # Low cost
            max_tokens=8192,
            rate_limit_rpm=60,
            is_free=False,
            is_local=False,
            priority=4
        )
        
        self.providers[LLMProvider.COHERE] = LLMConfig(
            provider=LLMProvider.COHERE,
            model_name="command-light",
            api_endpoint="https://api.cohere.ai/v1",
            api_key=os.getenv("COHERE_API_KEY"),
            cost_per_token=0.0000015,
            max_tokens=4096,
            rate_limit_rpm=100,
            is_free=False,
            is_local=False,
            priority=5
        )
        
        # Premium fallbacks (Priority 7-10)
        self.providers[LLMProvider.OPENAI] = LLMConfig(
            provider=LLMProvider.OPENAI,
            model_name="gpt-3.5-turbo",
            api_endpoint="https://api.openai.com/v1",
            api_key=os.getenv("OPENAI_API_KEY"),
            cost_per_token=0.000002,
            max_tokens=4096,
            rate_limit_rpm=60,
            is_free=False,
            is_local=False,
            priority=6
        )
        
        self.providers[LLMProvider.PERPLEXITY] = LLMConfig(
            provider=LLMProvider.PERPLEXITY,
            model_name="llama-3.1-sonar-small-128k-online",
            api_endpoint="https://api.perplexity.ai",
            api_key=os.getenv("PERPLEXITY_API_KEY"),
            cost_per_token=0.000002,
            max_tokens=4096,
            rate_limit_rpm=60,
            is_free=False,
            is_local=False,
            priority=7
        )
        
        # Claude as highest priority but expensive
        self.providers[LLMProvider.CLAUDE] = LLMConfig(
            provider=LLMProvider.CLAUDE,
            model_name="claude-3-haiku-20240307",
            api_endpoint="https://api.anthropic.com/v1",
            api_key=os.getenv("ANTHROPIC_API_KEY"),
            cost_per_token=0.00000025,
            max_tokens=4096,
            rate_limit_rpm=50,
            is_free=False,
            is_local=False,
            priority=8  # Lower priority for fallback system
        )
    
    def _init_database(self):
        """Initialize SQLite database for usage tracking"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create tables
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS llm_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                provider TEXT NOT NULL,
                model TEXT NOT NULL,
                tokens_used INTEGER,
                cost REAL,
                response_time REAL,
                success BOOLEAN,
                error TEXT,
                user_id TEXT,
                request_id TEXT
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS provider_status (
                provider TEXT PRIMARY KEY,
                status TEXT NOT NULL,
                last_updated DATETIME DEFAULT CURRENT_TIMESTAMP,
                error_count INTEGER DEFAULT 0,
                rate_limit_reset DATETIME
            )
        """)
        
        conn.commit()
        conn.close()
    
    def _load_config(self):
        """Load configuration from file if exists"""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r') as f:
                    config = json.load(f)
                    
                # Update provider configurations
                for provider_name, provider_config in config.get("providers", {}).items():
                    try:
                        provider = LLMProvider(provider_name)
                        if provider in self.providers:
                            # Update existing provider config
                            for key, value in provider_config.items():
                                if hasattr(self.providers[provider], key):
                                    setattr(self.providers[provider], key, value)
                    except ValueError:
                        logger.warning(f"Unknown provider in config: {provider_name}")
                        
            except Exception as e:
                logger.error(f"Failed to load config: {e}")
    
    def save_config(self):
        """Save current configuration to file"""
        config = {
            "providers": {
                provider.value: asdict(config) 
                for provider, config in self.providers.items()
            },
            "updated_at": datetime.now().isoformat()
        }
        
        with open(self.config_path, 'w') as f:
            json.dump(config, f, indent=2, default=str)
    
    async def initialize_session(self):
        """Initialize HTTP session"""
        if not self.session:
            connector = aiohttp.TCPConnector(limit=100)
            timeout = aiohttp.ClientTimeout(total=30)
            self.session = aiohttp.ClientSession(
                connector=connector,
                timeout=timeout
            )
    
    async def process_request(self, request: LLMRequest) -> LLMResponse:
        """Process LLM request with intelligent fallback"""
        await self.initialize_session()
        
        # Generate request ID if not provided
        if not request.request_id:
            request.request_id = f"req_{int(time.time())}_{hash(request.prompt) % 10000}"
        
        # Get available providers sorted by priority and status
        available_providers = self._get_available_providers(request)
        
        logger.info(f"Processing request {request.request_id} with {len(available_providers)} available providers")
        
        # Try each provider in order
        for provider_config in available_providers:
            try:
                logger.info(f"Attempting {provider_config.provider.value} for request {request.request_id}")
                
                response = await self._call_provider(provider_config, request)
                
                if response.success:
                    # Log successful usage
                    await self._log_usage(response, request)
                    
                    # Update provider status
                    await self._update_provider_status(provider_config.provider, "available", 0)
                    
                    logger.info(f"Request {request.request_id} completed successfully with {provider_config.provider.value}")
                    return response
                else:
                    # Handle specific errors
                    await self._handle_provider_error(provider_config, response.error)
                    
            except Exception as e:
                logger.error(f"Provider {provider_config.provider.value} failed: {e}")
                await self._handle_provider_error(provider_config, str(e))
                continue
        
        # All providers failed
        return LLMResponse(
            content="",
            provider=LLMProvider.CLAUDE,  # Default
            model="fallback",
            tokens_used=0,
            cost=0.0,
            response_time=0.0,
            success=False,
            error="All LLM providers unavailable"
        )
    
    def _get_available_providers(self, request: LLMRequest) -> List[LLMConfig]:
        """Get available providers sorted by priority and suitability"""
        available = []
        
        for provider in self.providers.values():
            # Check if provider is available
            if provider.status in ["available", "rate_limited"]:
                # Check if provider can handle the request
                if request.max_tokens <= provider.max_tokens:
                    available.append(provider)
        
        # Sort by priority (lower number = higher priority)
        available.sort(key=lambda p: (p.priority, p.cost_per_token))
        
        # For high priority requests, prefer faster/more reliable providers
        if request.priority <= 3:
            # Move local providers to front for high priority
            local_providers = [p for p in available if p.is_local]
            remote_providers = [p for p in available if not p.is_local]
            available = local_providers + remote_providers
        
        return available
    
    async def _call_provider(self, provider: LLMConfig, request: LLMRequest) -> LLMResponse:
        """Call specific LLM provider"""
        start_time = time.time()
        
        try:
            if provider.provider == LLMProvider.OLLAMA:
                return await self._call_ollama(provider, request, start_time)
            elif provider.provider == LLMProvider.OPENAI:
                return await self._call_openai_compatible(provider, request, start_time)
            elif provider.provider == LLMProvider.CLAUDE:
                return await self._call_claude(provider, request, start_time)
            elif provider.provider == LLMProvider.HUGGINGFACE:
                return await self._call_huggingface(provider, request, start_time)
            elif provider.provider == LLMProvider.GROQ:
                return await self._call_openai_compatible(provider, request, start_time)
            elif provider.provider == LLMProvider.TOGETHER:
                return await self._call_openai_compatible(provider, request, start_time)
            elif provider.provider == LLMProvider.COHERE:
                return await self._call_cohere(provider, request, start_time)
            elif provider.provider == LLMProvider.PERPLEXITY:
                return await self._call_openai_compatible(provider, request, start_time)
            else:
                raise ValueError(f"Unsupported provider: {provider.provider}")
                
        except Exception as e:
            response_time = time.time() - start_time
            return LLMResponse(
                content="",
                provider=provider.provider,
                model=provider.model_name,
                tokens_used=0,
                cost=0.0,
                response_time=response_time,
                success=False,
                error=str(e)
            )
    
    async def _call_ollama(self, provider: LLMConfig, request: LLMRequest, start_time: float) -> LLMResponse:
        """Call Ollama local LLM"""
        headers = {"Content-Type": "application/json"}
        
        payload = {
            "model": provider.model_name,
            "prompt": request.prompt,
            "stream": False,
            "options": {
                "temperature": request.temperature,
                "num_predict": request.max_tokens
            }
        }
        
        if request.system_prompt:
            payload["system"] = request.system_prompt
        
        async with self.session.post(
            f"{provider.api_endpoint}/api/generate",
            json=payload,
            headers=headers
        ) as response:
            response_time = time.time() - start_time
            
            if response.status == 200:
                data = await response.json()
                content = data.get("response", "")
                
                # Estimate tokens (rough approximation)
                tokens_used = len(content.split()) * 1.3
                
                return LLMResponse(
                    content=content,
                    provider=provider.provider,
                    model=provider.model_name,
                    tokens_used=int(tokens_used),
                    cost=0.0,  # Ollama is free
                    response_time=response_time,
                    success=True
                )
            else:
                error_text = await response.text()
                return LLMResponse(
                    content="",
                    provider=provider.provider,
                    model=provider.model_name,
                    tokens_used=0,
                    cost=0.0,
                    response_time=response_time,
                    success=False,
                    error=f"HTTP {response.status}: {error_text}"
                )
    
    async def _call_openai_compatible(self, provider: LLMConfig, request: LLMRequest, start_time: float) -> LLMResponse:
        """Call OpenAI-compatible API (OpenAI, Groq, Together, Perplexity)"""
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {provider.api_key}"
        }
        
        messages = []
        if request.system_prompt:
            messages.append({"role": "system", "content": request.system_prompt})
        messages.append({"role": "user", "content": request.prompt})
        
        payload = {
            "model": provider.model_name,
            "messages": messages,
            "max_tokens": request.max_tokens,
            "temperature": request.temperature
        }
        
        endpoint = f"{provider.api_endpoint}/chat/completions"
        
        async with self.session.post(endpoint, json=payload, headers=headers) as response:
            response_time = time.time() - start_time
            
            if response.status == 200:
                data = await response.json()
                
                content = data["choices"][0]["message"]["content"]
                tokens_used = data.get("usage", {}).get("total_tokens", len(content.split()) * 1.3)
                cost = tokens_used * provider.cost_per_token
                
                return LLMResponse(
                    content=content,
                    provider=provider.provider,
                    model=provider.model_name,
                    tokens_used=int(tokens_used),
                    cost=cost,
                    response_time=response_time,
                    success=True
                )
            else:
                error_text = await response.text()
                return LLMResponse(
                    content="",
                    provider=provider.provider,
                    model=provider.model_name,
                    tokens_used=0,
                    cost=0.0,
                    response_time=response_time,
                    success=False,
                    error=f"HTTP {response.status}: {error_text}"
                )
    
    async def _call_claude(self, provider: LLMConfig, request: LLMRequest, start_time: float) -> LLMResponse:
        """Call Claude API"""
        headers = {
            "Content-Type": "application/json",
            "X-API-Key": provider.api_key,
            "anthropic-version": "2023-06-01"
        }
        
        payload = {
            "model": provider.model_name,
            "max_tokens": request.max_tokens,
            "temperature": request.temperature,
            "messages": [{"role": "user", "content": request.prompt}]
        }
        
        if request.system_prompt:
            payload["system"] = request.system_prompt
        
        endpoint = f"{provider.api_endpoint}/messages"
        
        async with self.session.post(endpoint, json=payload, headers=headers) as response:
            response_time = time.time() - start_time
            
            if response.status == 200:
                data = await response.json()
                
                content = data["content"][0]["text"]
                tokens_used = data.get("usage", {}).get("input_tokens", 0) + data.get("usage", {}).get("output_tokens", 0)
                cost = tokens_used * provider.cost_per_token
                
                return LLMResponse(
                    content=content,
                    provider=provider.provider,
                    model=provider.model_name,
                    tokens_used=tokens_used,
                    cost=cost,
                    response_time=response_time,
                    success=True
                )
            else:
                error_text = await response.text()
                return LLMResponse(
                    content="",
                    provider=provider.provider,
                    model=provider.model_name,
                    tokens_used=0,
                    cost=0.0,
                    response_time=response_time,
                    success=False,
                    error=f"HTTP {response.status}: {error_text}"
                )
    
    async def _call_huggingface(self, provider: LLMConfig, request: LLMRequest, start_time: float) -> LLMResponse:
        """Call Hugging Face Inference API"""
        headers = {
            "Authorization": f"Bearer {provider.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "inputs": request.prompt,
            "parameters": {
                "max_new_tokens": request.max_tokens,
                "temperature": request.temperature,
                "return_full_text": False
            }
        }
        
        endpoint = f"{provider.api_endpoint}/models/{provider.model_name}"
        
        async with self.session.post(endpoint, json=payload, headers=headers) as response:
            response_time = time.time() - start_time
            
            if response.status == 200:
                data = await response.json()
                
                if isinstance(data, list) and len(data) > 0:
                    content = data[0].get("generated_text", "")
                else:
                    content = str(data)
                
                tokens_used = len(content.split()) * 1.3
                
                return LLMResponse(
                    content=content,
                    provider=provider.provider,
                    model=provider.model_name,
                    tokens_used=int(tokens_used),
                    cost=0.0,  # Hugging Face free tier
                    response_time=response_time,
                    success=True
                )
            else:
                error_text = await response.text()
                return LLMResponse(
                    content="",
                    provider=provider.provider,
                    model=provider.model_name,
                    tokens_used=0,
                    cost=0.0,
                    response_time=response_time,
                    success=False,
                    error=f"HTTP {response.status}: {error_text}"
                )
    
    async def _call_cohere(self, provider: LLMConfig, request: LLMRequest, start_time: float) -> LLMResponse:
        """Call Cohere API"""
        headers = {
            "Authorization": f"Bearer {provider.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": provider.model_name,
            "prompt": request.prompt,
            "max_tokens": request.max_tokens,
            "temperature": request.temperature
        }
        
        endpoint = f"{provider.api_endpoint}/generate"
        
        async with self.session.post(endpoint, json=payload, headers=headers) as response:
            response_time = time.time() - start_time
            
            if response.status == 200:
                data = await response.json()
                
                content = data["generations"][0]["text"]
                tokens_used = data.get("meta", {}).get("billed_units", {}).get("output_tokens", len(content.split()) * 1.3)
                cost = tokens_used * provider.cost_per_token
                
                return LLMResponse(
                    content=content,
                    provider=provider.provider,
                    model=provider.model_name,
                    tokens_used=int(tokens_used),
                    cost=cost,
                    response_time=response_time,
                    success=True
                )
            else:
                error_text = await response.text()
                return LLMResponse(
                    content="",
                    provider=provider.provider,
                    model=provider.model_name,
                    tokens_used=0,
                    cost=0.0,
                    response_time=response_time,
                    success=False,
                    error=f"HTTP {response.status}: {error_text}"
                )
    
    async def _handle_provider_error(self, provider: LLMConfig, error: str):
        """Handle provider errors and update status"""
        provider.error_count += 1
        
        # Check for specific error types
        if "rate limit" in error.lower():
            provider.status = "rate_limited"
            # Reset after rate limit period
            await self._update_provider_status(provider.provider, "rate_limited", provider.error_count)
        elif "capacity" in error.lower() or "overloaded" in error.lower():
            provider.status = "capacity_exceeded"
            await self._update_provider_status(provider.provider, "capacity_exceeded", provider.error_count)
        elif provider.error_count >= 3:
            provider.status = "down"
            await self._update_provider_status(provider.provider, "down", provider.error_count)
        
        logger.warning(f"Provider {provider.provider.value} error: {error}")
    
    async def _update_provider_status(self, provider: LLMProvider, status: str, error_count: int):
        """Update provider status in database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT OR REPLACE INTO provider_status 
            (provider, status, last_updated, error_count) 
            VALUES (?, ?, ?, ?)
        """, (provider.value, status, datetime.now(), error_count))
        
        conn.commit()
        conn.close()
    
    async def _log_usage(self, response: LLMResponse, request: LLMRequest):
        """Log LLM usage to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO llm_usage 
            (provider, model, tokens_used, cost, response_time, success, error, user_id, request_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            response.provider.value,
            response.model,
            response.tokens_used,
            response.cost,
            response.response_time,
            response.success,
            response.error,
            request.user_id,
            request.request_id
        ))
        
        conn.commit()
        conn.close()
    
    async def get_usage_stats(self, hours: int = 24) -> Dict[str, Any]:
        """Get usage statistics for the last N hours"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        since = datetime.now() - timedelta(hours=hours)
        
        # Total usage stats
        cursor.execute("""
            SELECT 
                provider,
                COUNT(*) as requests,
                SUM(tokens_used) as total_tokens,
                SUM(cost) as total_cost,
                AVG(response_time) as avg_response_time,
                SUM(CASE WHEN success = 1 THEN 1 ELSE 0 END) as successful_requests
            FROM llm_usage 
            WHERE timestamp > ? 
            GROUP BY provider
        """, (since,))
        
        provider_stats = {}
        for row in cursor.fetchall():
            provider_stats[row[0]] = {
                "requests": row[1],
                "total_tokens": row[2] or 0,
                "total_cost": row[3] or 0.0,
                "avg_response_time": row[4] or 0.0,
                "successful_requests": row[5],
                "success_rate": (row[5] / row[1]) * 100 if row[1] > 0 else 0
            }
        
        # Overall stats
        cursor.execute("""
            SELECT 
                COUNT(*) as total_requests,
                SUM(tokens_used) as total_tokens,
                SUM(cost) as total_cost,
                AVG(response_time) as avg_response_time
            FROM llm_usage 
            WHERE timestamp > ?
        """, (since,))
        
        overall = cursor.fetchone()
        
        conn.close()
        
        return {
            "time_period_hours": hours,
            "overall": {
                "total_requests": overall[0] or 0,
                "total_tokens": overall[1] or 0,
                "total_cost": overall[2] or 0.0,
                "avg_response_time": overall[3] or 0.0
            },
            "by_provider": provider_stats,
            "cost_savings": self._calculate_cost_savings(provider_stats)
        }
    
    def _calculate_cost_savings(self, provider_stats: Dict[str, Any]) -> Dict[str, float]:
        """Calculate cost savings from using free/cheap providers"""
        # Assume Claude pricing as baseline
        claude_cost_per_token = 0.000008  # Claude-3 pricing
        
        total_tokens = sum(stats.get("total_tokens", 0) for stats in provider_stats.values())
        actual_cost = sum(stats.get("total_cost", 0) for stats in provider_stats.values())
        baseline_cost = total_tokens * claude_cost_per_token
        
        savings = baseline_cost - actual_cost
        savings_percentage = (savings / baseline_cost * 100) if baseline_cost > 0 else 0
        
        return {
            "total_savings_usd": savings,
            "savings_percentage": savings_percentage,
            "baseline_cost": baseline_cost,
            "actual_cost": actual_cost
        }
    
    async def health_check(self) -> Dict[str, Any]:
        """Check health of all LLM providers"""
        health_status = {}
        
        for provider_name, provider_config in self.providers.items():
            try:
                # Simple health check request
                test_request = LLMRequest(
                    prompt="Hello",
                    max_tokens=10,
                    temperature=0.1,
                    priority=10  # Low priority for health check
                )
                
                response = await self._call_provider(provider_config, test_request)
                
                health_status[provider_name.value] = {
                    "status": "healthy" if response.success else "unhealthy",
                    "response_time": response.response_time,
                    "error": response.error,
                    "last_checked": datetime.now().isoformat()
                }
                
            except Exception as e:
                health_status[provider_name.value] = {
                    "status": "error",
                    "error": str(e),
                    "last_checked": datetime.now().isoformat()
                }
        
        return health_status
    
    async def close(self):
        """Close HTTP session and cleanup"""
        if self.session:
            await self.session.close()

# Usage example and integration helpers
class EcosystemLLMManager:
    """Integration layer for Claude Code Ecosystem Hub"""
    
    def __init__(self):
        self.fallback_system = FreeLLMFallbackSystem()
        self.claude_available = True
        self.fallback_enabled = True
    
    async def generate_response(self, prompt: str, system_prompt: str = None, 
                              max_tokens: int = 1000, temperature: float = 0.7,
                              user_id: str = None, priority: int = 5) -> LLMResponse:
        """Generate response with automatic fallback"""
        
        request = LLMRequest(
            prompt=prompt,
            max_tokens=max_tokens,
            temperature=temperature,
            system_prompt=system_prompt,
            user_id=user_id,
            priority=priority
        )
        
        # Try Claude first if available and not at capacity
        if self.claude_available and priority <= 5:
            try:
                # Check Claude capacity/rate limits here
                # If Claude is at capacity, fall back to free LLMs
                pass
            except Exception as e:
                logger.warning(f"Claude unavailable, falling back: {e}")
                self.claude_available = False
        
        # Use fallback system
        if not self.claude_available or self.fallback_enabled:
            return await self.fallback_system.process_request(request)
        
        # This would be the normal Claude call
        # return await self._call_claude_direct(request)
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive LLM system status"""
        usage_stats = await self.fallback_system.get_usage_stats()
        health_status = await self.fallback_system.health_check()
        
        return {
            "claude_available": self.claude_available,
            "fallback_enabled": self.fallback_enabled,
            "usage_stats": usage_stats,
            "provider_health": health_status,
            "cost_optimization": usage_stats.get("cost_savings", {})
        }

# Global instance for the ecosystem
llm_manager = EcosystemLLMManager()

# Usage example
async def demo_fallback_system():
    """Demonstration of the fallback system"""
    try:
        # Test various requests
        test_requests = [
            ("Hello, how are you?", 1),  # High priority
            ("What is the weather like?", 5),  # Medium priority
            ("Tell me a long story about AI", 8),  # Low priority
        ]
        
        for prompt, priority in test_requests:
            print(f"\nTesting request (priority {priority}): {prompt[:30]}...")
            
            response = await llm_manager.generate_response(
                prompt=prompt,
                priority=priority,
                max_tokens=100
            )
            
            print(f"Provider: {response.provider.value}")
            print(f"Success: {response.success}")
            print(f"Cost: ${response.cost:.6f}")
            print(f"Response time: {response.response_time:.2f}s")
            if response.content:
                print(f"Response: {response.content[:100]}...")
        
        # Get system status
        status = await llm_manager.get_system_status()
        print(f"\nSystem Status: {json.dumps(status, indent=2, default=str)}")
        
    except Exception as e:
        logger.error(f"Demo failed: {e}")
    finally:
        await llm_manager.fallback_system.close()

if __name__ == "__main__":
    # Run demo
    asyncio.run(demo_fallback_system())