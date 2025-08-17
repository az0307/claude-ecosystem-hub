"""
Best-of Platforms Connector for Claude Code Ecosystem Hub
Comprehensive integration with well-known best-of platforms and industry leaders
"""

import asyncio
import aiohttp
import json
import logging
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from enum import Enum
import os
from urllib.parse import urljoin

logger = logging.getLogger(__name__)

class PlatformType(Enum):
    API = "api"
    WEBHOOK = "webhook"
    DATABASE = "database"
    MESSAGING = "messaging"
    STORAGE = "storage"
    ANALYTICS = "analytics"
    AI_SERVICE = "ai_service"
    COLLABORATION = "collaboration"
    ECOMMERCE = "ecommerce"
    FINANCE = "finance"

@dataclass
class PlatformConfig:
    name: str
    description: str
    base_url: str
    platform_type: PlatformType
    auth_type: str  # bearer, api_key, oauth2, basic
    capabilities: List[str]
    tier: str  # enterprise, professional, startup, free
    pricing_model: str
    integration_complexity: int  # 1-5, 1=simple, 5=complex
    status: str = "disconnected"
    api_key: Optional[str] = None
    rate_limits: Optional[Dict[str, int]] = None
    webhook_url: Optional[str] = None
    
    def __post_init__(self):
        if self.capabilities is None:
            self.capabilities = []
        if self.rate_limits is None:
            self.rate_limits = {"requests_per_minute": 60}

class BestOfPlatformsConnector:
    """Comprehensive connector for industry-leading platforms"""
    
    def __init__(self):
        self.platforms: Dict[str, PlatformConfig] = {}
        self.active_connections: Dict[str, Dict[str, Any]] = {}
        self.session: Optional[aiohttp.ClientSession] = None
        
        self.init_enterprise_platforms()
        self.init_ai_services()
        self.init_communication_platforms()
        self.init_development_platforms()
        self.init_analytics_platforms()
        self.init_business_platforms()
        self.init_finance_platforms()
        self.init_collaboration_platforms()
    
    def init_enterprise_platforms(self):
        """Initialize enterprise-grade platforms"""
        enterprise_platforms = [
            PlatformConfig(
                name="Salesforce",
                description="World's #1 CRM platform with AI-powered automation",
                base_url="https://api.salesforce.com",
                platform_type=PlatformType.API,
                auth_type="oauth2",
                capabilities=["crm", "sales_automation", "marketing", "analytics", "ai_insights"],
                tier="enterprise",
                pricing_model="per_user_monthly",
                integration_complexity=4,
                rate_limits={"requests_per_minute": 100}
            ),
            PlatformConfig(
                name="Microsoft_365",
                description="Comprehensive productivity suite with Teams, SharePoint, Exchange",
                base_url="https://graph.microsoft.com",
                platform_type=PlatformType.API,
                auth_type="oauth2",
                capabilities=["email", "calendar", "documents", "teams", "sharepoint", "onedrive"],
                tier="enterprise",
                pricing_model="per_user_monthly",
                integration_complexity=3,
                rate_limits={"requests_per_minute": 200}
            ),
            PlatformConfig(
                name="Google_Workspace",
                description="Google's business productivity platform",
                base_url="https://www.googleapis.com",
                platform_type=PlatformType.API,
                auth_type="oauth2",
                capabilities=["gmail", "calendar", "drive", "docs", "sheets", "meet"],
                tier="enterprise",
                pricing_model="per_user_monthly",
                integration_complexity=3,
                rate_limits={"requests_per_minute": 150}
            ),
            PlatformConfig(
                name="ServiceNow",
                description="Enterprise service management platform",
                base_url="https://api.servicenow.com",
                platform_type=PlatformType.API,
                auth_type="oauth2",
                capabilities=["itsm", "hr", "workflow_automation", "incident_management"],
                tier="enterprise",
                pricing_model="per_user_monthly",
                integration_complexity=4,
                rate_limits={"requests_per_minute": 80}
            )
        ]
        
        for platform in enterprise_platforms:
            self.platforms[platform.name] = platform
    
    def init_ai_services(self):
        """Initialize AI service platforms"""
        ai_platforms = [
            PlatformConfig(
                name="OpenAI",
                description="Leading AI platform with GPT models and advanced AI services",
                base_url="https://api.openai.com",
                platform_type=PlatformType.AI_SERVICE,
                auth_type="bearer",
                capabilities=["text_generation", "image_generation", "embeddings", "fine_tuning", "assistants"],
                tier="professional",
                pricing_model="usage_based",
                integration_complexity=2,
                rate_limits={"requests_per_minute": 60}
            ),
            PlatformConfig(
                name="Anthropic",
                description="AI safety focused platform with Claude models",
                base_url="https://api.anthropic.com",
                platform_type=PlatformType.AI_SERVICE,
                auth_type="bearer",
                capabilities=["text_generation", "analysis", "reasoning", "coding", "safety"],
                tier="professional",
                pricing_model="usage_based",
                integration_complexity=2,
                rate_limits={"requests_per_minute": 50}
            ),
            PlatformConfig(
                name="Azure_OpenAI",
                description="Enterprise OpenAI services through Microsoft Azure",
                base_url="https://api.cognitive.microsoft.com",
                platform_type=PlatformType.AI_SERVICE,
                auth_type="api_key",
                capabilities=["gpt_models", "embeddings", "enterprise_security", "compliance"],
                tier="enterprise",
                pricing_model="usage_based",
                integration_complexity=3,
                rate_limits={"requests_per_minute": 120}
            ),
            PlatformConfig(
                name="Hugging_Face",
                description="Open-source AI platform with model hub and inference APIs",
                base_url="https://api-inference.huggingface.co",
                platform_type=PlatformType.AI_SERVICE,
                auth_type="bearer",
                capabilities=["model_inference", "datasets", "spaces", "transformers"],
                tier="startup",
                pricing_model="freemium",
                integration_complexity=2,
                rate_limits={"requests_per_minute": 100}
            )
        ]
        
        for platform in ai_platforms:
            self.platforms[platform.name] = platform
    
    def init_communication_platforms(self):
        """Initialize communication and messaging platforms"""
        comm_platforms = [
            PlatformConfig(
                name="Slack",
                description="Leading business communication platform",
                base_url="https://slack.com/api",
                platform_type=PlatformType.MESSAGING,
                auth_type="oauth2",
                capabilities=["messaging", "channels", "bots", "workflows", "integrations"],
                tier="professional",
                pricing_model="per_user_monthly",
                integration_complexity=3,
                rate_limits={"requests_per_minute": 50}
            ),
            PlatformConfig(
                name="Discord",
                description="Communication platform for communities and teams",
                base_url="https://discord.com/api",
                platform_type=PlatformType.MESSAGING,
                auth_type="bearer",
                capabilities=["voice", "text", "bots", "communities", "webhooks"],
                tier="startup",
                pricing_model="freemium",
                integration_complexity=2,
                rate_limits={"requests_per_minute": 50}
            ),
            PlatformConfig(
                name="Telegram",
                description="Secure messaging platform with powerful bot API",
                base_url="https://api.telegram.org",
                platform_type=PlatformType.MESSAGING,
                auth_type="bearer",
                capabilities=["messaging", "bots", "channels", "voice", "file_sharing"],
                tier="free",
                pricing_model="free",
                integration_complexity=1,
                rate_limits={"requests_per_minute": 30}
            ),
            PlatformConfig(
                name="Twilio",
                description="Communications platform for SMS, voice, and video",
                base_url="https://api.twilio.com",
                platform_type=PlatformType.MESSAGING,
                auth_type="basic",
                capabilities=["sms", "voice", "video", "email", "whatsapp"],
                tier="professional",
                pricing_model="usage_based",
                integration_complexity=2,
                rate_limits={"requests_per_minute": 100}
            )
        ]
        
        for platform in comm_platforms:
            self.platforms[platform.name] = platform
    
    def init_development_platforms(self):
        """Initialize development and DevOps platforms"""
        dev_platforms = [
            PlatformConfig(
                name="GitHub",
                description="Leading platform for version control and collaboration",
                base_url="https://api.github.com",
                platform_type=PlatformType.API,
                auth_type="bearer",
                capabilities=["repositories", "issues", "pull_requests", "actions", "packages"],
                tier="professional",
                pricing_model="per_user_monthly",
                integration_complexity=2,
                rate_limits={"requests_per_minute": 60}
            ),
            PlatformConfig(
                name="GitLab",
                description="Complete DevOps platform for software development",
                base_url="https://gitlab.com/api/v4",
                platform_type=PlatformType.API,
                auth_type="bearer",
                capabilities=["repositories", "ci_cd", "issue_tracking", "security", "monitoring"],
                tier="professional",
                pricing_model="per_user_monthly",
                integration_complexity=3,
                rate_limits={"requests_per_minute": 100}
            ),
            PlatformConfig(
                name="Jira",
                description="Leading project management and issue tracking platform",
                base_url="https://api.atlassian.com",
                platform_type=PlatformType.API,
                auth_type="oauth2",
                capabilities=["issue_tracking", "project_management", "agile", "reporting"],
                tier="professional",
                pricing_model="per_user_monthly",
                integration_complexity=3,
                rate_limits={"requests_per_minute": 100}
            ),
            PlatformConfig(
                name="Docker_Hub",
                description="Container registry and image management platform",
                base_url="https://hub.docker.com/v2",
                platform_type=PlatformType.API,
                auth_type="bearer",
                capabilities=["container_registry", "image_management", "webhooks"],
                tier="startup",
                pricing_model="freemium",
                integration_complexity=2,
                rate_limits={"requests_per_minute": 100}
            )
        ]
        
        for platform in dev_platforms:
            self.platforms[platform.name] = platform
    
    def init_analytics_platforms(self):
        """Initialize analytics and monitoring platforms"""
        analytics_platforms = [
            PlatformConfig(
                name="Google_Analytics",
                description="Web analytics platform for tracking user behavior",
                base_url="https://analyticsreporting.googleapis.com",
                platform_type=PlatformType.ANALYTICS,
                auth_type="oauth2",
                capabilities=["web_analytics", "user_tracking", "conversion_tracking", "reporting"],
                tier="professional",
                pricing_model="freemium",
                integration_complexity=3,
                rate_limits={"requests_per_minute": 100}
            ),
            PlatformConfig(
                name="Mixpanel",
                description="Advanced product analytics platform",
                base_url="https://mixpanel.com/api",
                platform_type=PlatformType.ANALYTICS,
                auth_type="bearer",
                capabilities=["event_tracking", "user_analytics", "cohort_analysis", "a_b_testing"],
                tier="professional",
                pricing_model="usage_based",
                integration_complexity=2,
                rate_limits={"requests_per_minute": 60}
            ),
            PlatformConfig(
                name="Datadog",
                description="Monitoring and analytics platform for cloud applications",
                base_url="https://api.datadoghq.com",
                platform_type=PlatformType.ANALYTICS,
                auth_type="api_key",
                capabilities=["infrastructure_monitoring", "apm", "logs", "security_monitoring"],
                tier="enterprise",
                pricing_model="usage_based",
                integration_complexity=3,
                rate_limits={"requests_per_minute": 100}
            ),
            PlatformConfig(
                name="New_Relic",
                description="Observability platform for monitoring applications",
                base_url="https://api.newrelic.com",
                platform_type=PlatformType.ANALYTICS,
                auth_type="api_key",
                capabilities=["apm", "infrastructure", "browser_monitoring", "synthetics"],
                tier="enterprise",
                pricing_model="usage_based",
                integration_complexity=3,
                rate_limits={"requests_per_minute": 100}
            )
        ]
        
        for platform in analytics_platforms:
            self.platforms[platform.name] = platform
    
    def init_business_platforms(self):
        """Initialize business and e-commerce platforms"""
        business_platforms = [
            PlatformConfig(
                name="Shopify",
                description="Leading e-commerce platform for online stores",
                base_url="https://api.shopify.com",
                platform_type=PlatformType.ECOMMERCE,
                auth_type="bearer",
                capabilities=["store_management", "products", "orders", "customers", "payments"],
                tier="professional",
                pricing_model="transaction_based",
                integration_complexity=3,
                rate_limits={"requests_per_minute": 40}
            ),
            PlatformConfig(
                name="WooCommerce",
                description="WordPress e-commerce platform",
                base_url="https://woocommerce.com/wp-json/wc/v3",
                platform_type=PlatformType.ECOMMERCE,
                auth_type="basic",
                capabilities=["products", "orders", "customers", "coupons", "reports"],
                tier="startup",
                pricing_model="freemium",
                integration_complexity=2,
                rate_limits={"requests_per_minute": 60}
            ),
            PlatformConfig(
                name="HubSpot",
                description="Comprehensive CRM and marketing platform",
                base_url="https://api.hubapi.com",
                platform_type=PlatformType.API,
                auth_type="bearer",
                capabilities=["crm", "marketing", "sales", "service", "cms"],
                tier="professional",
                pricing_model="per_user_monthly",
                integration_complexity=3,
                rate_limits={"requests_per_minute": 100}
            ),
            PlatformConfig(
                name="Mailchimp",
                description="Email marketing and automation platform",
                base_url="https://api.mailchimp.com/3.0",
                platform_type=PlatformType.API,
                auth_type="bearer",
                capabilities=["email_marketing", "automation", "audience_management", "analytics"],
                tier="professional",
                pricing_model="subscriber_based",
                integration_complexity=2,
                rate_limits={"requests_per_minute": 60}
            )
        ]
        
        for platform in business_platforms:
            self.platforms[platform.name] = platform
    
    def init_finance_platforms(self):
        """Initialize financial and payment platforms"""
        finance_platforms = [
            PlatformConfig(
                name="Stripe",
                description="Leading online payment processing platform",
                base_url="https://api.stripe.com",
                platform_type=PlatformType.FINANCE,
                auth_type="bearer",
                capabilities=["payments", "subscriptions", "invoicing", "marketplace", "connect"],
                tier="professional",
                pricing_model="transaction_based",
                integration_complexity=2,
                rate_limits={"requests_per_minute": 100}
            ),
            PlatformConfig(
                name="PayPal",
                description="Global digital payments platform",
                base_url="https://api.paypal.com",
                platform_type=PlatformType.FINANCE,
                auth_type="oauth2",
                capabilities=["payments", "invoicing", "subscriptions", "payouts"],
                tier="professional",
                pricing_model="transaction_based",
                integration_complexity=3,
                rate_limits={"requests_per_minute": 50}
            ),
            PlatformConfig(
                name="QuickBooks",
                description="Small business accounting platform",
                base_url="https://api.intuit.com",
                platform_type=PlatformType.FINANCE,
                auth_type="oauth2",
                capabilities=["accounting", "invoicing", "expenses", "reporting", "payroll"],
                tier="professional",
                pricing_model="per_user_monthly",
                integration_complexity=4,
                rate_limits={"requests_per_minute": 100}
            ),
            PlatformConfig(
                name="Plaid",
                description="Financial data network and API platform",
                base_url="https://api.plaid.com",
                platform_type=PlatformType.FINANCE,
                auth_type="bearer",
                capabilities=["account_data", "transactions", "identity", "assets", "liabilities"],
                tier="professional",
                pricing_model="usage_based",
                integration_complexity=3,
                rate_limits={"requests_per_minute": 100}
            )
        ]
        
        for platform in finance_platforms:
            self.platforms[platform.name] = platform
    
    def init_collaboration_platforms(self):
        """Initialize collaboration and productivity platforms"""
        collab_platforms = [
            PlatformConfig(
                name="Notion",
                description="All-in-one workspace for notes, docs, and collaboration",
                base_url="https://api.notion.com",
                platform_type=PlatformType.COLLABORATION,
                auth_type="bearer",
                capabilities=["databases", "pages", "blocks", "users", "comments"],
                tier="professional",
                pricing_model="per_user_monthly",
                integration_complexity=3,
                rate_limits={"requests_per_minute": 3}
            ),
            PlatformConfig(
                name="Airtable",
                description="Cloud collaboration service with database capabilities",
                base_url="https://api.airtable.com",
                platform_type=PlatformType.DATABASE,
                auth_type="bearer",
                capabilities=["tables", "records", "automation", "forms", "views"],
                tier="professional",
                pricing_model="per_user_monthly",
                integration_complexity=2,
                rate_limits={"requests_per_minute": 5}
            ),
            PlatformConfig(
                name="Trello",
                description="Visual project management platform with boards and cards",
                base_url="https://api.trello.com",
                platform_type=PlatformType.COLLABORATION,
                auth_type="oauth2",
                capabilities=["boards", "cards", "lists", "automation", "power_ups"],
                tier="startup",
                pricing_model="freemium",
                integration_complexity=2,
                rate_limits={"requests_per_minute": 100}
            ),
            PlatformConfig(
                name="Asana",
                description="Team collaboration and project management platform",
                base_url="https://app.asana.com/api/1.0",
                platform_type=PlatformType.COLLABORATION,
                auth_type="bearer",
                capabilities=["tasks", "projects", "teams", "portfolios", "goals"],
                tier="professional",
                pricing_model="per_user_monthly",
                integration_complexity=3,
                rate_limits={"requests_per_minute": 150}
            )
        ]
        
        for platform in collab_platforms:
            self.platforms[platform.name] = platform
    
    async def initialize_session(self):
        """Initialize HTTP session for platform communications"""
        if not self.session:
            connector = aiohttp.TCPConnector(limit=100, limit_per_host=20)
            timeout = aiohttp.ClientTimeout(total=30)
            self.session = aiohttp.ClientSession(
                connector=connector,
                timeout=timeout,
                headers={
                    'User-Agent': 'Claude-Ecosystem-Hub/1.0.0',
                    'Accept': 'application/json'
                }
            )
    
    async def connect_platform(self, platform_name: str, credentials: Dict[str, Any]) -> Dict[str, Any]:
        """Connect to a specific platform"""
        if platform_name not in self.platforms:
            return {"success": False, "error": f"Platform {platform_name} not found"}
        
        platform = self.platforms[platform_name]
        
        try:
            await self.initialize_session()
            
            # Set up authentication
            headers = {}
            auth = None
            
            if platform.auth_type == "bearer":
                api_key = credentials.get("api_key") or credentials.get("token")
                if api_key:
                    headers["Authorization"] = f"Bearer {api_key}"
                    platform.api_key = api_key
            elif platform.auth_type == "api_key":
                api_key = credentials.get("api_key")
                if api_key:
                    headers["X-API-Key"] = api_key
                    platform.api_key = api_key
            elif platform.auth_type == "basic":
                username = credentials.get("username")
                password = credentials.get("password")
                if username and password:
                    auth = aiohttp.BasicAuth(username, password)
            elif platform.auth_type == "oauth2":
                access_token = credentials.get("access_token")
                if access_token:
                    headers["Authorization"] = f"Bearer {access_token}"
            
            # Test connection
            test_endpoint = self._get_test_endpoint(platform)
            async with self.session.get(
                test_endpoint,
                headers=headers,
                auth=auth
            ) as response:
                if response.status in [200, 201]:
                    platform.status = "connected"
                    self.active_connections[platform_name] = {
                        "connected_at": datetime.now().isoformat(),
                        "platform_type": platform.platform_type.value,
                        "capabilities": platform.capabilities,
                        "rate_limits": platform.rate_limits
                    }
                    return {
                        "success": True,
                        "platform": platform_name,
                        "capabilities": platform.capabilities,
                        "status": "connected"
                    }
                else:
                    platform.status = "error"
                    response_text = await response.text()
                    return {
                        "success": False,
                        "platform": platform_name,
                        "error": f"Connection failed with status {response.status}: {response_text}"
                    }
        
        except Exception as e:
            platform.status = "error"
            logger.error(f"Failed to connect to {platform_name}: {e}")
            return {
                "success": False,
                "platform": platform_name,
                "error": str(e)
            }
    
    def _get_test_endpoint(self, platform: PlatformConfig) -> str:
        """Get test endpoint for platform connection verification"""
        test_endpoints = {
            "Salesforce": "/services/data/v55.0/",
            "GitHub": "/user",
            "Slack": "/auth.test",
            "Stripe": "/v1/account",
            "OpenAI": "/v1/models",
            "Notion": "/v1/users/me",
            "HubSpot": "/contacts/v1/lists",
            "Shopify": "/admin/api/2023-01/shop.json",
            "Google_Analytics": "/v4/reports:batchGet",
            "Airtable": "/v0/meta/whoami",
            "Twilio": "/2010-04-01/Accounts.json"
        }
        
        endpoint = test_endpoints.get(platform.name, "/")
        return urljoin(platform.base_url, endpoint)
    
    async def execute_action(self, platform_name: str, action: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Execute an action on a specific platform"""
        if platform_name not in self.platforms:
            return {"success": False, "error": f"Platform {platform_name} not found"}
        
        if platform_name not in self.active_connections:
            return {"success": False, "error": f"Platform {platform_name} not connected"}
        
        platform = self.platforms[platform_name]
        
        try:
            await self.initialize_session()
            
            # Build request
            headers = {"Content-Type": "application/json"}
            auth = None
            
            if platform.auth_type == "bearer" and platform.api_key:
                headers["Authorization"] = f"Bearer {platform.api_key}"
            elif platform.auth_type == "api_key" and platform.api_key:
                headers["X-API-Key"] = platform.api_key
            
            # Map actions to endpoints (simplified)
            endpoint = self._map_action_to_endpoint(platform, action)
            url = urljoin(platform.base_url, endpoint)
            
            payload = {
                "action": action,
                "parameters": params or {},
                "timestamp": datetime.now().isoformat()
            }
            
            async with self.session.post(
                url,
                json=payload,
                headers=headers,
                auth=auth
            ) as response:
                result = await response.json() if response.content_type == 'application/json' else await response.text()
                return {
                    "success": response.status in [200, 201, 202],
                    "platform": platform_name,
                    "action": action,
                    "result": result,
                    "status_code": response.status
                }
        
        except Exception as e:
            logger.error(f"Action execution failed on {platform_name}: {e}")
            return {
                "success": False,
                "platform": platform_name,
                "action": action,
                "error": str(e)
            }
    
    def _map_action_to_endpoint(self, platform: PlatformConfig, action: str) -> str:
        """Map actions to platform-specific endpoints"""
        # This is a simplified mapping - in production, this would be much more comprehensive
        action_maps = {
            "GitHub": {
                "create_issue": "/repos/{owner}/{repo}/issues",
                "get_user": "/user",
                "list_repos": "/user/repos"
            },
            "Slack": {
                "send_message": "/chat.postMessage",
                "create_channel": "/conversations.create",
                "get_users": "/users.list"
            },
            "Stripe": {
                "create_payment": "/v1/payment_intents",
                "get_customers": "/v1/customers",
                "create_subscription": "/v1/subscriptions"
            }
        }
        
        platform_actions = action_maps.get(platform.name, {})
        return platform_actions.get(action, "/")
    
    async def batch_connect(self, connections: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """Connect to multiple platforms simultaneously"""
        tasks = []
        for platform_name, credentials in connections.items():
            tasks.append(self.connect_platform(platform_name, credentials))
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        summary = {
            "total_attempted": len(connections),
            "successful_connections": 0,
            "failed_connections": 0,
            "results": {}
        }
        
        platform_names = list(connections.keys())
        for i, result in enumerate(results):
            platform_name = platform_names[i]
            if isinstance(result, Exception):
                summary["results"][platform_name] = {
                    "success": False,
                    "error": str(result)
                }
                summary["failed_connections"] += 1
            else:
                summary["results"][platform_name] = result
                if result.get("success"):
                    summary["successful_connections"] += 1
                else:
                    summary["failed_connections"] += 1
        
        return summary
    
    def get_platforms_by_type(self, platform_type: PlatformType) -> List[PlatformConfig]:
        """Get all platforms of a specific type"""
        return [platform for platform in self.platforms.values() if platform.platform_type == platform_type]
    
    def get_platforms_by_tier(self, tier: str) -> List[PlatformConfig]:
        """Get all platforms in a specific tier"""
        return [platform for platform in self.platforms.values() if platform.tier == tier]
    
    def get_connected_platforms(self) -> List[PlatformConfig]:
        """Get all currently connected platforms"""
        return [platform for platform in self.platforms.values() if platform.status == "connected"]
    
    def get_integration_overview(self) -> Dict[str, Any]:
        """Get comprehensive integration overview"""
        overview = {
            "total_platforms": len(self.platforms),
            "connected_platforms": len(self.active_connections),
            "by_type": {},
            "by_tier": {},
            "by_status": {},
            "by_complexity": {},
            "platforms": {}
        }
        
        for platform in self.platforms.values():
            # Count by type
            type_name = platform.platform_type.value
            if type_name not in overview["by_type"]:
                overview["by_type"][type_name] = 0
            overview["by_type"][type_name] += 1
            
            # Count by tier
            if platform.tier not in overview["by_tier"]:
                overview["by_tier"][platform.tier] = 0
            overview["by_tier"][platform.tier] += 1
            
            # Count by status
            if platform.status not in overview["by_status"]:
                overview["by_status"][platform.status] = 0
            overview["by_status"][platform.status] += 1
            
            # Count by complexity
            complexity_key = f"level_{platform.integration_complexity}"
            if complexity_key not in overview["by_complexity"]:
                overview["by_complexity"][complexity_key] = 0
            overview["by_complexity"][complexity_key] += 1
            
            # Individual platform details
            overview["platforms"][platform.name] = {
                "name": platform.name,
                "description": platform.description,
                "type": platform.platform_type.value,
                "tier": platform.tier,
                "status": platform.status,
                "capabilities": platform.capabilities,
                "complexity": platform.integration_complexity,
                "pricing_model": platform.pricing_model,
                "connected": platform.name in self.active_connections
            }
        
        return overview
    
    async def health_check_all(self) -> Dict[str, Any]:
        """Perform health check on all connected platforms"""
        results = {}
        
        for platform_name in self.active_connections.keys():
            platform = self.platforms[platform_name]
            
            try:
                await self.initialize_session()
                
                headers = {}
                auth = None
                
                if platform.auth_type == "bearer" and platform.api_key:
                    headers["Authorization"] = f"Bearer {platform.api_key}"
                elif platform.auth_type == "api_key" and platform.api_key:
                    headers["X-API-Key"] = platform.api_key
                
                test_endpoint = self._get_test_endpoint(platform)
                start_time = datetime.now()
                
                async with self.session.get(
                    test_endpoint,
                    headers=headers,
                    auth=auth
                ) as response:
                    end_time = datetime.now()
                    response_time = (end_time - start_time).total_seconds()
                    
                    results[platform_name] = {
                        "status": "healthy" if response.status in [200, 201] else "unhealthy",
                        "response_time": response_time,
                        "status_code": response.status,
                        "last_checked": end_time.isoformat(),
                        "rate_limit_remaining": response.headers.get("X-RateLimit-Remaining", "unknown")
                    }
            
            except Exception as e:
                results[platform_name] = {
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
        for platform in self.platforms.values():
            if platform.status == "connected":
                platform.status = "disconnected"
    
    def export_configuration(self, file_path: str):
        """Export platform configuration to JSON file"""
        config_data = {
            "platforms": {name: asdict(platform) for name, platform in self.platforms.items()},
            "active_connections": self.active_connections,
            "exported_at": datetime.now().isoformat()
        }
        
        # Remove sensitive data
        for platform_config in config_data["platforms"].values():
            platform_config.pop("api_key", None)
        
        with open(file_path, 'w') as f:
            json.dump(config_data, f, indent=2, default=str)

# Global instance for the ecosystem
best_of_connector = BestOfPlatformsConnector()

# Usage example
async def demo_platform_connections():
    """Demonstration of platform connections"""
    try:
        # Get integration overview
        overview = best_of_connector.get_integration_overview()
        print(f"Integration overview: {json.dumps(overview, indent=2)}")
        
        # Example connections (with dummy credentials)
        connections = {
            "GitHub": {"api_key": "ghp_example_token"},
            "Slack": {"api_key": "xoxb-example-token"},
            "OpenAI": {"api_key": "sk-example-key"}
        }
        
        # Batch connect
        results = await best_of_connector.batch_connect(connections)
        print(f"Connection results: {json.dumps(results, indent=2)}")
        
        # Health check
        health = await best_of_connector.health_check_all()
        print(f"Health check: {json.dumps(health, indent=2)}")
        
    except Exception as e:
        logger.error(f"Demo failed: {e}")
    finally:
        await best_of_connector.close()

if __name__ == "__main__":
    # Run demo
    asyncio.run(demo_platform_connections())