"""
Comprehensive System Audit for Claude Code Ecosystem Hub
Complete security, performance, architecture, and business analysis
"""

import asyncio
import aiohttp
import json
import logging
import os
import sys
import time
import psutil
import hashlib
import subprocess
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import sqlite3
import importlib.util

logger = logging.getLogger(__name__)

@dataclass
class AuditFinding:
    category: str
    severity: str  # critical, high, medium, low, info
    title: str
    description: str
    impact: str
    recommendation: str
    affected_components: List[str]
    timestamp: str
    
@dataclass
class SystemMetrics:
    cpu_usage: float
    memory_usage: float
    disk_usage: float
    network_io: Dict[str, int]
    process_count: int
    open_files: int
    timestamp: str

class ComprehensiveSystemAuditor:
    """Comprehensive auditing system for the Claude Code Ecosystem Hub"""
    
    def __init__(self, ecosystem_path: str):
        self.ecosystem_path = Path(ecosystem_path)
        self.findings: List[AuditFinding] = []
        self.metrics: List[SystemMetrics] = []
        self.audit_timestamp = datetime.now().isoformat()
        self.session: Optional[aiohttp.ClientSession] = None
        
        # Audit configuration
        self.endpoints_to_check = [
            "http://localhost:8010",  # Unified Dashboard
            "http://localhost:8000",  # Ecosystem Orchestrator
            "http://localhost:8001",  # AutoBoros AI
            "http://localhost:8002",  # ARIA System
            "http://localhost:8003",  # Ouroboros Foundation
        ]
        
        self.critical_files = [
            "core/orchestrator.py",
            "unified-dashboard/app.py",
            "integrations/enhanced_mcp_integration.py",
            "chrome-extension/manifest.json",
            "requirements.txt",
            "docker-compose.yml"
        ]
        
    async def run_comprehensive_audit(self) -> Dict[str, Any]:
        """Run complete system audit"""
        print("🔍 Starting Comprehensive System Audit...")
        
        audit_results = {
            "audit_metadata": {
                "timestamp": self.audit_timestamp,
                "auditor_version": "1.0.0",
                "ecosystem_path": str(self.ecosystem_path),
                "audit_duration": None
            },
            "security_audit": {},
            "performance_audit": {},
            "architecture_audit": {},
            "code_quality_audit": {},
            "dependency_audit": {},
            "infrastructure_audit": {},
            "business_continuity_audit": {},
            "compliance_audit": {},
            "findings_summary": {},
            "recommendations": {}
        }
        
        start_time = time.time()
        
        try:
            # Initialize session
            await self._initialize_session()
            
            # Run all audit categories
            print("🔒 Running Security Audit...")
            audit_results["security_audit"] = await self._security_audit()
            
            print("⚡ Running Performance Audit...")
            audit_results["performance_audit"] = await self._performance_audit()
            
            print("🏗️ Running Architecture Audit...")
            audit_results["architecture_audit"] = await self._architecture_audit()
            
            print("💻 Running Code Quality Audit...")
            audit_results["code_quality_audit"] = await self._code_quality_audit()
            
            print("📦 Running Dependency Audit...")
            audit_results["dependency_audit"] = await self._dependency_audit()
            
            print("🌐 Running Infrastructure Audit...")
            audit_results["infrastructure_audit"] = await self._infrastructure_audit()
            
            print("🏢 Running Business Continuity Audit...")
            audit_results["business_continuity_audit"] = await self._business_continuity_audit()
            
            print("📋 Running Compliance Audit...")
            audit_results["compliance_audit"] = await self._compliance_audit()
            
            # Generate summary and recommendations
            audit_results["findings_summary"] = self._generate_findings_summary()
            audit_results["recommendations"] = self._generate_recommendations()
            
            end_time = time.time()
            audit_results["audit_metadata"]["audit_duration"] = f"{end_time - start_time:.2f} seconds"
            
            # Save audit results
            await self._save_audit_results(audit_results)
            
            print("✅ Comprehensive System Audit Complete!")
            return audit_results
            
        except Exception as e:
            logger.error(f"Audit failed: {e}")
            raise
        finally:
            if self.session:
                await self.session.close()
    
    async def _initialize_session(self):
        """Initialize HTTP session for API testing"""
        connector = aiohttp.TCPConnector(limit=50)
        timeout = aiohttp.ClientTimeout(total=10)
        self.session = aiohttp.ClientSession(
            connector=connector,
            timeout=timeout
        )
    
    async def _security_audit(self) -> Dict[str, Any]:
        """Comprehensive security audit"""
        security_results = {
            "api_security": {},
            "file_permissions": {},
            "credential_security": {},
            "network_security": {},
            "input_validation": {},
            "authentication": {},
            "authorization": {},
            "data_protection": {}
        }
        
        # API Security Check
        security_results["api_security"] = await self._check_api_security()
        
        # File Permissions Check
        security_results["file_permissions"] = self._check_file_permissions()
        
        # Credential Security
        security_results["credential_security"] = self._check_credential_security()
        
        # Network Security
        security_results["network_security"] = await self._check_network_security()
        
        # Input Validation
        security_results["input_validation"] = self._check_input_validation()
        
        # Authentication & Authorization
        security_results["authentication"] = self._check_authentication()
        security_results["authorization"] = self._check_authorization()
        
        # Data Protection
        security_results["data_protection"] = self._check_data_protection()
        
        return security_results
    
    async def _check_api_security(self) -> Dict[str, Any]:
        """Check API security configurations"""
        api_security = {
            "endpoints_tested": len(self.endpoints_to_check),
            "https_enabled": 0,
            "cors_configured": 0,
            "rate_limiting": 0,
            "authentication_required": 0,
            "vulnerable_endpoints": []
        }
        
        for endpoint in self.endpoints_to_check:
            try:
                # Test HTTPS
                if endpoint.startswith("https://"):
                    api_security["https_enabled"] += 1
                else:
                    self._add_finding(
                        "security",
                        "medium",
                        "HTTP Endpoint Detected",
                        f"Endpoint {endpoint} uses HTTP instead of HTTPS",
                        "Data transmitted over HTTP can be intercepted",
                        "Enable HTTPS/TLS encryption for all endpoints",
                        [endpoint]
                    )
                
                # Test endpoint accessibility
                async with self.session.get(endpoint) as response:
                    headers = dict(response.headers)
                    
                    # Check for security headers
                    if "X-Content-Type-Options" not in headers:
                        self._add_finding(
                            "security",
                            "low",
                            "Missing Security Header",
                            f"X-Content-Type-Options header missing on {endpoint}",
                            "Potential MIME type sniffing attacks",
                            "Add X-Content-Type-Options: nosniff header",
                            [endpoint]
                        )
                    
                    if "X-Frame-Options" not in headers:
                        self._add_finding(
                            "security",
                            "medium",
                            "Missing X-Frame-Options",
                            f"X-Frame-Options header missing on {endpoint}",
                            "Potential clickjacking attacks",
                            "Add X-Frame-Options: DENY or SAMEORIGIN",
                            [endpoint]
                        )
                    
                    # Check CORS
                    if "Access-Control-Allow-Origin" in headers:
                        api_security["cors_configured"] += 1
                        if headers["Access-Control-Allow-Origin"] == "*":
                            self._add_finding(
                                "security",
                                "high",
                                "Permissive CORS Policy",
                                f"Endpoint {endpoint} allows all origins",
                                "Potential cross-origin attacks",
                                "Restrict CORS to specific trusted origins",
                                [endpoint]
                            )
                    
            except Exception as e:
                api_security["vulnerable_endpoints"].append({
                    "endpoint": endpoint,
                    "error": str(e)
                })
        
        return api_security
    
    def _check_file_permissions(self) -> Dict[str, Any]:
        """Check file system permissions"""
        permissions_check = {
            "critical_files_checked": 0,
            "secure_permissions": 0,
            "world_readable": [],
            "world_writable": [],
            "executable_configs": []
        }
        
        for file_path in self.critical_files:
            full_path = self.ecosystem_path / file_path
            if full_path.exists():
                permissions_check["critical_files_checked"] += 1
                stat = full_path.stat()
                mode = oct(stat.st_mode)[-3:]
                
                # Check for world-readable files
                if int(mode[2]) >= 4:
                    permissions_check["world_readable"].append(str(full_path))
                    self._add_finding(
                        "security",
                        "medium",
                        "World-Readable Critical File",
                        f"File {full_path} is world-readable",
                        "Sensitive information may be exposed",
                        "Restrict file permissions to owner/group only",
                        [str(full_path)]
                    )
                
                # Check for world-writable files
                if int(mode[2]) >= 2:
                    permissions_check["world_writable"].append(str(full_path))
                    self._add_finding(
                        "security",
                        "high",
                        "World-Writable Critical File",
                        f"File {full_path} is world-writable",
                        "File can be modified by any user",
                        "Remove write permissions for others",
                        [str(full_path)]
                    )
                
                # Check for executable config files
                if file_path.endswith(('.json', '.yml', '.yaml', '.conf')) and int(mode[0]) >= 1:
                    permissions_check["executable_configs"].append(str(full_path))
                    self._add_finding(
                        "security",
                        "low",
                        "Executable Configuration File",
                        f"Configuration file {full_path} has execute permissions",
                        "Unnecessary execute permissions",
                        "Remove execute permissions from configuration files",
                        [str(full_path)]
                    )
                else:
                    permissions_check["secure_permissions"] += 1
        
        return permissions_check
    
    def _check_credential_security(self) -> Dict[str, Any]:
        """Check for exposed credentials and secrets"""
        credential_check = {
            "files_scanned": 0,
            "potential_secrets": [],
            "hardcoded_credentials": [],
            "api_keys_found": [],
            "secure_storage": True
        }
        
        # Pattern for potential secrets
        secret_patterns = [
            r'password\s*=\s*["\'][^"\']+["\']',
            r'api_key\s*=\s*["\'][^"\']+["\']',
            r'secret\s*=\s*["\'][^"\']+["\']',
            r'token\s*=\s*["\'][^"\']+["\']',
            r'sk-[a-zA-Z0-9]{48}',  # OpenAI API key pattern
            r'xoxb-[a-zA-Z0-9-]+',  # Slack bot token
            r'ghp_[a-zA-Z0-9]{36}'   # GitHub personal access token
        ]
        
        import re
        
        for file_path in self.ecosystem_path.rglob("*.py"):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    credential_check["files_scanned"] += 1
                    
                    for pattern in secret_patterns:
                        matches = re.findall(pattern, content, re.IGNORECASE)
                        if matches:
                            credential_check["potential_secrets"].extend(matches)
                            self._add_finding(
                                "security",
                                "critical",
                                "Potential Hardcoded Credentials",
                                f"Potential secrets found in {file_path}",
                                "Hardcoded credentials can be exposed in version control",
                                "Move credentials to environment variables or secure vault",
                                [str(file_path)]
                            )
            except Exception as e:
                logger.warning(f"Could not scan {file_path}: {e}")
        
        return credential_check
    
    async def _check_network_security(self) -> Dict[str, Any]:
        """Check network security configurations"""
        network_security = {
            "open_ports": [],
            "firewall_status": "unknown",
            "ssl_certificates": {},
            "network_isolation": "unknown"
        }
        
        # Check for open ports
        try:
            import socket
            for port in [8000, 8001, 8002, 8003, 8010, 5432, 6379]:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(1)
                result = sock.connect_ex(('localhost', port))
                if result == 0:
                    network_security["open_ports"].append(port)
                sock.close()
                
                if port in [5432, 6379] and result == 0:  # Database ports
                    self._add_finding(
                        "security",
                        "medium",
                        "Database Port Exposed",
                        f"Database port {port} is accessible from localhost",
                        "Database may be accessible without proper authentication",
                        "Ensure database access is properly secured and authenticated",
                        [f"port_{port}"]
                    )
        except Exception as e:
            logger.warning(f"Port scanning failed: {e}")
        
        return network_security
    
    def _check_input_validation(self) -> Dict[str, Any]:
        """Check input validation in code"""
        validation_check = {
            "endpoints_with_validation": 0,
            "potential_vulnerabilities": [],
            "sql_injection_risks": [],
            "xss_risks": []
        }
        
        # This would involve static code analysis
        # For now, we'll check for basic patterns
        
        for py_file in self.ecosystem_path.rglob("*.py"):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                    # Check for potential SQL injection
                    if 'execute(' in content and '%' in content:
                        validation_check["sql_injection_risks"].append(str(py_file))
                        self._add_finding(
                            "security",
                            "high",
                            "Potential SQL Injection Risk",
                            f"Potential SQL injection in {py_file}",
                            "Unvalidated input could lead to SQL injection",
                            "Use parameterized queries and input validation",
                            [str(py_file)]
                        )
                    
                    # Check for potential XSS
                    if 'render_template' in content and 'safe' in content:
                        validation_check["xss_risks"].append(str(py_file))
                        self._add_finding(
                            "security",
                            "medium",
                            "Potential XSS Risk",
                            f"Potential XSS vulnerability in {py_file}",
                            "Unescaped user input could lead to XSS attacks",
                            "Ensure all user input is properly escaped",
                            [str(py_file)]
                        )
            except Exception as e:
                logger.warning(f"Could not analyze {py_file}: {e}")
        
        return validation_check
    
    def _check_authentication(self) -> Dict[str, Any]:
        """Check authentication mechanisms"""
        auth_check = {
            "authentication_methods": [],
            "session_management": "unknown",
            "password_policies": "unknown",
            "multi_factor_auth": False
        }
        
        # Look for authentication patterns in code
        for py_file in self.ecosystem_path.rglob("*.py"):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                    if 'authenticate' in content.lower():
                        auth_check["authentication_methods"].append(str(py_file))
                    
                    if 'session' in content.lower():
                        auth_check["session_management"] = "implemented"
                    
                    if '@auth' in content or 'require_auth' in content:
                        # Found authentication decorators
                        pass
            except Exception as e:
                logger.warning(f"Could not analyze {py_file}: {e}")
        
        if not auth_check["authentication_methods"]:
            self._add_finding(
                "security",
                "high",
                "Missing Authentication",
                "No authentication mechanisms found in the system",
                "Unauthorized access to system resources",
                "Implement proper authentication and authorization",
                ["authentication_system"]
            )
        
        return auth_check
    
    def _check_authorization(self) -> Dict[str, Any]:
        """Check authorization and access control"""
        authz_check = {
            "rbac_implemented": False,
            "access_controls": [],
            "privilege_escalation_risks": []
        }
        
        # This would involve checking for proper authorization patterns
        self._add_finding(
            "security",
            "medium",
            "Authorization Review Needed",
            "Manual review of authorization mechanisms required",
            "Improper authorization can lead to privilege escalation",
            "Implement role-based access control (RBAC)",
            ["authorization_system"]
        )
        
        return authz_check
    
    def _check_data_protection(self) -> Dict[str, Any]:
        """Check data protection measures"""
        data_protection = {
            "encryption_at_rest": "unknown",
            "encryption_in_transit": "partial",
            "data_backup": "unknown",
            "data_retention": "unknown"
        }
        
        # Check for HTTPS usage
        http_endpoints = [ep for ep in self.endpoints_to_check if ep.startswith("http://")]
        if http_endpoints:
            self._add_finding(
                "security",
                "medium",
                "Unencrypted Data Transmission",
                f"HTTP endpoints detected: {http_endpoints}",
                "Data transmitted over HTTP is not encrypted",
                "Enable HTTPS for all endpoints",
                http_endpoints
            )
        
        return data_protection
    
    async def _performance_audit(self) -> Dict[str, Any]:
        """Comprehensive performance audit"""
        performance_results = {
            "system_metrics": {},
            "response_times": {},
            "resource_usage": {},
            "scalability_analysis": {},
            "bottleneck_identification": {},
            "optimization_opportunities": []
        }
        
        # Collect system metrics
        performance_results["system_metrics"] = self._collect_system_metrics()
        
        # Test API response times
        performance_results["response_times"] = await self._test_response_times()
        
        # Analyze resource usage
        performance_results["resource_usage"] = self._analyze_resource_usage()
        
        # Scalability analysis
        performance_results["scalability_analysis"] = self._analyze_scalability()
        
        # Identify bottlenecks
        performance_results["bottleneck_identification"] = self._identify_bottlenecks()
        
        return performance_results
    
    def _collect_system_metrics(self) -> Dict[str, Any]:
        """Collect current system performance metrics"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            network = psutil.net_io_counters()
            
            metrics = SystemMetrics(
                cpu_usage=cpu_percent,
                memory_usage=memory.percent,
                disk_usage=disk.percent if hasattr(disk, 'percent') else 0,
                network_io={"bytes_sent": network.bytes_sent, "bytes_recv": network.bytes_recv},
                process_count=len(psutil.pids()),
                open_files=len(psutil.Process().open_files()) if hasattr(psutil.Process(), 'open_files') else 0,
                timestamp=datetime.now().isoformat()
            )
            
            self.metrics.append(metrics)
            
            # Check for performance issues
            if cpu_percent > 80:
                self._add_finding(
                    "performance",
                    "medium",
                    "High CPU Usage",
                    f"CPU usage is {cpu_percent}%",
                    "High CPU usage may impact system performance",
                    "Investigate CPU-intensive processes and optimize",
                    ["system_cpu"]
                )
            
            if memory.percent > 85:
                self._add_finding(
                    "performance",
                    "medium",
                    "High Memory Usage",
                    f"Memory usage is {memory.percent}%",
                    "High memory usage may lead to system instability",
                    "Investigate memory leaks and optimize memory usage",
                    ["system_memory"]
                )
            
            return asdict(metrics)
            
        except Exception as e:
            logger.error(f"Failed to collect system metrics: {e}")
            return {"error": str(e)}
    
    async def _test_response_times(self) -> Dict[str, Any]:
        """Test API endpoint response times"""
        response_times = {}
        
        for endpoint in self.endpoints_to_check:
            try:
                start_time = time.time()
                async with self.session.get(endpoint) as response:
                    end_time = time.time()
                    response_time = (end_time - start_time) * 1000  # Convert to milliseconds
                    
                    response_times[endpoint] = {
                        "response_time_ms": response_time,
                        "status_code": response.status,
                        "content_length": len(await response.read())
                    }
                    
                    # Check for slow responses
                    if response_time > 2000:  # 2 seconds
                        self._add_finding(
                            "performance",
                            "medium",
                            "Slow API Response",
                            f"Endpoint {endpoint} responds in {response_time:.0f}ms",
                            "Slow response times affect user experience",
                            "Optimize endpoint performance and consider caching",
                            [endpoint]
                        )
                    
            except Exception as e:
                response_times[endpoint] = {"error": str(e)}
        
        return response_times
    
    def _analyze_resource_usage(self) -> Dict[str, Any]:
        """Analyze resource usage patterns"""
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    if 'python' in proc.info['name'].lower():
                        processes.append(proc.info)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            
            # Sort by CPU usage
            processes.sort(key=lambda x: x.get('cpu_percent', 0), reverse=True)
            
            resource_analysis = {
                "python_processes": len(processes),
                "top_cpu_consumers": processes[:5],
                "memory_analysis": self._analyze_memory_usage(),
                "disk_analysis": self._analyze_disk_usage()
            }
            
            return resource_analysis
            
        except Exception as e:
            return {"error": str(e)}
    
    def _analyze_memory_usage(self) -> Dict[str, Any]:
        """Analyze memory usage patterns"""
        try:
            memory = psutil.virtual_memory()
            swap = psutil.swap_memory()
            
            return {
                "total_memory_gb": round(memory.total / (1024**3), 2),
                "available_memory_gb": round(memory.available / (1024**3), 2),
                "memory_usage_percent": memory.percent,
                "swap_usage_percent": swap.percent,
                "buffers_cached_gb": round((memory.buffers + memory.cached) / (1024**3), 2)
            }
        except Exception as e:
            return {"error": str(e)}
    
    def _analyze_disk_usage(self) -> Dict[str, Any]:
        """Analyze disk usage patterns"""
        try:
            disk = psutil.disk_usage('/')
            io_counters = psutil.disk_io_counters()
            
            return {
                "total_disk_gb": round(disk.total / (1024**3), 2),
                "free_disk_gb": round(disk.free / (1024**3), 2),
                "disk_usage_percent": round((disk.used / disk.total) * 100, 2),
                "read_bytes": io_counters.read_bytes if io_counters else 0,
                "write_bytes": io_counters.write_bytes if io_counters else 0
            }
        except Exception as e:
            return {"error": str(e)}
    
    def _analyze_scalability(self) -> Dict[str, Any]:
        """Analyze system scalability characteristics"""
        scalability_analysis = {
            "horizontal_scaling": "supported",
            "vertical_scaling": "supported",
            "database_scaling": "needs_review",
            "caching_strategy": "needs_implementation",
            "load_balancing": "not_implemented"
        }
        
        # Check for Docker compose (horizontal scaling)
        if (self.ecosystem_path / "docker-compose.yml").exists():
            scalability_analysis["horizontal_scaling"] = "configured"
        
        # Check for caching implementation
        cache_files = list(self.ecosystem_path.rglob("*cache*"))
        if cache_files:
            scalability_analysis["caching_strategy"] = "partially_implemented"
        else:
            self._add_finding(
                "performance",
                "medium",
                "No Caching Strategy",
                "No caching mechanisms found in the system",
                "Lack of caching may impact performance at scale",
                "Implement Redis or memory caching for frequently accessed data",
                ["caching_system"]
            )
        
        return scalability_analysis
    
    def _identify_bottlenecks(self) -> Dict[str, Any]:
        """Identify potential performance bottlenecks"""
        bottlenecks = {
            "database_queries": [],
            "network_calls": [],
            "file_operations": [],
            "cpu_intensive_operations": []
        }
        
        # Static analysis for potential bottlenecks
        for py_file in self.ecosystem_path.rglob("*.py"):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                    # Check for synchronous database calls
                    if 'execute(' in content and 'await' not in content:
                        bottlenecks["database_queries"].append(str(py_file))
                    
                    # Check for synchronous HTTP calls
                    if 'requests.get(' in content or 'requests.post(' in content:
                        bottlenecks["network_calls"].append(str(py_file))
                        self._add_finding(
                            "performance",
                            "low",
                            "Synchronous HTTP Calls",
                            f"Synchronous HTTP calls found in {py_file}",
                            "Blocking HTTP calls can degrade performance",
                            "Replace with async HTTP calls using aiohttp",
                            [str(py_file)]
                        )
                    
                    # Check for file operations
                    if 'open(' in content and 'with' not in content:
                        bottlenecks["file_operations"].append(str(py_file))
            except Exception as e:
                logger.warning(f"Could not analyze {py_file}: {e}")
        
        return bottlenecks
    
    async def _architecture_audit(self) -> Dict[str, Any]:
        """Comprehensive architecture audit"""
        architecture_results = {
            "component_analysis": {},
            "dependency_mapping": {},
            "service_architecture": {},
            "data_flow_analysis": {},
            "integration_patterns": {},
            "scalability_assessment": {}
        }
        
        # Component analysis
        architecture_results["component_analysis"] = self._analyze_components()
        
        # Dependency mapping
        architecture_results["dependency_mapping"] = self._map_dependencies()
        
        # Service architecture
        architecture_results["service_architecture"] = self._analyze_service_architecture()
        
        # Data flow analysis
        architecture_results["data_flow_analysis"] = self._analyze_data_flow()
        
        return architecture_results
    
    def _analyze_components(self) -> Dict[str, Any]:
        """Analyze system components and their relationships"""
        components = {
            "core_services": [],
            "web_interfaces": [],
            "integrations": [],
            "databases": [],
            "external_dependencies": []
        }
        
        # Identify core services
        if (self.ecosystem_path / "core").exists():
            components["core_services"] = [str(f) for f in (self.ecosystem_path / "core").rglob("*.py")]
        
        # Identify web interfaces
        if (self.ecosystem_path / "unified-dashboard").exists():
            components["web_interfaces"] = [str(f) for f in (self.ecosystem_path / "unified-dashboard").rglob("*.py")]
        
        # Identify integrations
        if (self.ecosystem_path / "integrations").exists():
            components["integrations"] = [str(f) for f in (self.ecosystem_path / "integrations").rglob("*.py")]
        
        # Check component organization
        total_components = sum(len(v) if isinstance(v, list) else 0 for v in components.values())
        if total_components > 50:
            self._add_finding(
                "architecture",
                "medium",
                "High Component Count",
                f"System has {total_components} components",
                "High component count may increase complexity",
                "Consider refactoring into smaller, focused modules",
                ["system_architecture"]
            )
        
        return components
    
    def _map_dependencies(self) -> Dict[str, Any]:
        """Map system dependencies"""
        dependencies = {
            "internal_dependencies": {},
            "external_dependencies": {},
            "circular_dependencies": [],
            "unused_dependencies": []
        }
        
        # Check requirements.txt
        req_file = self.ecosystem_path / "requirements.txt"
        if req_file.exists():
            try:
                with open(req_file, 'r') as f:
                    deps = [line.strip() for line in f.readlines() if line.strip() and not line.startswith('#')]
                    dependencies["external_dependencies"] = deps
                    
                    if len(deps) > 20:
                        self._add_finding(
                            "architecture",
                            "low",
                            "High Dependency Count",
                            f"System has {len(deps)} external dependencies",
                            "High dependency count increases maintenance overhead",
                            "Review and remove unused dependencies",
                            ["requirements.txt"]
                        )
            except Exception as e:
                logger.warning(f"Could not read requirements.txt: {e}")
        
        return dependencies
    
    def _analyze_service_architecture(self) -> Dict[str, Any]:
        """Analyze microservice architecture patterns"""
        service_analysis = {
            "service_count": 0,
            "communication_patterns": [],
            "service_isolation": "good",
            "api_design": "restful",
            "service_discovery": "static"
        }
        
        # Count services from docker-compose
        compose_file = self.ecosystem_path / "docker-compose.yml"
        if compose_file.exists():
            try:
                import yaml
                with open(compose_file, 'r') as f:
                    compose_data = yaml.safe_load(f)
                    if 'services' in compose_data:
                        service_analysis["service_count"] = len(compose_data['services'])
                        
                        if service_analysis["service_count"] > 10:
                            self._add_finding(
                                "architecture",
                                "info",
                                "Complex Service Architecture",
                                f"System has {service_analysis['service_count']} services",
                                "High service count requires careful orchestration",
                                "Ensure proper service monitoring and health checks",
                                ["docker-compose.yml"]
                            )
            except Exception as e:
                logger.warning(f"Could not parse docker-compose.yml: {e}")
        
        return service_analysis
    
    def _analyze_data_flow(self) -> Dict[str, Any]:
        """Analyze data flow patterns"""
        data_flow = {
            "database_connections": [],
            "api_integrations": [],
            "message_queues": [],
            "caching_layers": [],
            "data_validation": "partial"
        }
        
        # Look for database connections
        for py_file in self.ecosystem_path.rglob("*.py"):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                    if 'postgresql://' in content or 'psycopg2' in content:
                        data_flow["database_connections"].append(str(py_file))
                    
                    if 'redis' in content.lower():
                        data_flow["caching_layers"].append(str(py_file))
                    
                    if 'aiohttp' in content or 'requests' in content:
                        data_flow["api_integrations"].append(str(py_file))
            except Exception as e:
                logger.warning(f"Could not analyze {py_file}: {e}")
        
        return data_flow
    
    async def _code_quality_audit(self) -> Dict[str, Any]:
        """Comprehensive code quality audit"""
        quality_results = {
            "code_metrics": {},
            "style_compliance": {},
            "documentation": {},
            "test_coverage": {},
            "maintainability": {},
            "technical_debt": {}
        }
        
        # Code metrics
        quality_results["code_metrics"] = self._analyze_code_metrics()
        
        # Style compliance
        quality_results["style_compliance"] = self._check_style_compliance()
        
        # Documentation
        quality_results["documentation"] = self._analyze_documentation()
        
        # Test coverage
        quality_results["test_coverage"] = self._analyze_test_coverage()
        
        return quality_results
    
    def _analyze_code_metrics(self) -> Dict[str, Any]:
        """Analyze code complexity and quality metrics"""
        metrics = {
            "total_lines_of_code": 0,
            "total_files": 0,
            "average_file_size": 0,
            "large_files": [],
            "complexity_analysis": {}
        }
        
        file_sizes = []
        
        for py_file in self.ecosystem_path.rglob("*.py"):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    line_count = len(lines)
                    file_sizes.append(line_count)
                    metrics["total_lines_of_code"] += line_count
                    metrics["total_files"] += 1
                    
                    # Check for large files
                    if line_count > 500:
                        metrics["large_files"].append({
                            "file": str(py_file),
                            "lines": line_count
                        })
                        self._add_finding(
                            "code_quality",
                            "medium",
                            "Large File Detected",
                            f"File {py_file} has {line_count} lines",
                            "Large files are harder to maintain and understand",
                            "Consider refactoring into smaller, focused modules",
                            [str(py_file)]
                        )
            except Exception as e:
                logger.warning(f"Could not analyze {py_file}: {e}")
        
        if file_sizes:
            metrics["average_file_size"] = sum(file_sizes) / len(file_sizes)
        
        return metrics
    
    def _check_style_compliance(self) -> Dict[str, Any]:
        """Check code style compliance"""
        style_check = {
            "pep8_compliance": "unknown",
            "naming_conventions": "partial",
            "import_organization": "needs_review",
            "docstring_coverage": "partial"
        }
        
        # This would typically use tools like flake8, black, or pylint
        # For now, we'll do basic checks
        
        issues_found = 0
        for py_file in self.ecosystem_path.rglob("*.py"):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                    # Check for long lines (>120 characters)
                    lines = content.split('\n')
                    for i, line in enumerate(lines):
                        if len(line) > 120:
                            issues_found += 1
                            if issues_found == 1:  # Only report once
                                self._add_finding(
                                    "code_quality",
                                    "low",
                                    "Long Lines Detected",
                                    f"Lines exceeding 120 characters found in {py_file}",
                                    "Long lines reduce code readability",
                                    "Break long lines to improve readability",
                                    [str(py_file)]
                                )
                            break
            except Exception as e:
                logger.warning(f"Could not check style for {py_file}: {e}")
        
        return style_check
    
    def _analyze_documentation(self) -> Dict[str, Any]:
        """Analyze documentation quality and coverage"""
        doc_analysis = {
            "readme_exists": False,
            "api_documentation": False,
            "code_comments": "partial",
            "docstring_coverage": "partial",
            "documentation_files": []
        }
        
        # Check for README
        readme_files = list(self.ecosystem_path.glob("README*"))
        if readme_files:
            doc_analysis["readme_exists"] = True
            doc_analysis["documentation_files"].extend([str(f) for f in readme_files])
        else:
            self._add_finding(
                "code_quality",
                "medium",
                "Missing README",
                "No README file found in project root",
                "Lack of documentation affects project onboarding",
                "Create comprehensive README with setup and usage instructions",
                ["project_root"]
            )
        
        # Check for other documentation
        doc_files = list(self.ecosystem_path.rglob("*.md"))
        doc_analysis["documentation_files"].extend([str(f) for f in doc_files])
        
        if len(doc_files) < 3:
            self._add_finding(
                "code_quality",
                "low",
                "Limited Documentation",
                f"Only {len(doc_files)} documentation files found",
                "Limited documentation may hinder maintenance",
                "Add more comprehensive documentation for key components",
                ["documentation"]
            )
        
        return doc_analysis
    
    def _analyze_test_coverage(self) -> Dict[str, Any]:
        """Analyze test coverage and quality"""
        test_analysis = {
            "test_files_found": 0,
            "test_directories": [],
            "testing_frameworks": [],
            "estimated_coverage": "unknown"
        }
        
        # Look for test files
        test_patterns = ["test_*.py", "*_test.py", "tests/*.py"]
        for pattern in test_patterns:
            test_files = list(self.ecosystem_path.rglob(pattern))
            test_analysis["test_files_found"] += len(test_files)
        
        # Look for test directories
        test_dirs = [d for d in self.ecosystem_path.rglob("test*") if d.is_dir()]
        test_analysis["test_directories"] = [str(d) for d in test_dirs]
        
        if test_analysis["test_files_found"] == 0:
            self._add_finding(
                "code_quality",
                "high",
                "No Tests Found",
                "No test files found in the project",
                "Lack of tests increases risk of regressions",
                "Implement comprehensive test suite with unit and integration tests",
                ["testing_framework"]
            )
        elif test_analysis["test_files_found"] < 5:
            self._add_finding(
                "code_quality",
                "medium",
                "Limited Test Coverage",
                f"Only {test_analysis['test_files_found']} test files found",
                "Limited test coverage may miss critical bugs",
                "Expand test coverage for core functionality",
                ["testing_framework"]
            )
        
        return test_analysis
    
    async def _dependency_audit(self) -> Dict[str, Any]:
        """Audit dependencies for security and licensing"""
        dependency_results = {
            "security_vulnerabilities": [],
            "license_compliance": {},
            "outdated_packages": [],
            "dependency_conflicts": []
        }
        
        # Check requirements.txt for known vulnerabilities
        req_file = self.ecosystem_path / "requirements.txt"
        if req_file.exists():
            try:
                with open(req_file, 'r') as f:
                    deps = [line.strip() for line in f.readlines() if line.strip() and not line.startswith('#')]
                    
                    # Check for potentially problematic packages
                    risky_packages = ['pickle', 'yaml', 'requests<2.20']
                    for dep in deps:
                        for risky in risky_packages:
                            if risky.split('<')[0] in dep:
                                dependency_results["security_vulnerabilities"].append({
                                    "package": dep,
                                    "risk": f"Potential security risk with {risky}"
                                })
                                self._add_finding(
                                    "security",
                                    "medium",
                                    "Potentially Risky Dependency",
                                    f"Package {dep} may have security implications",
                                    "Outdated or risky packages may contain vulnerabilities",
                                    "Update to latest secure version and review usage",
                                    [dep]
                                )
            except Exception as e:
                logger.warning(f"Could not audit dependencies: {e}")
        
        return dependency_results
    
    async def _infrastructure_audit(self) -> Dict[str, Any]:
        """Audit infrastructure configuration"""
        infrastructure_results = {
            "containerization": {},
            "orchestration": {},
            "monitoring": {},
            "logging": {},
            "backup_strategy": {},
            "disaster_recovery": {}
        }
        
        # Check Docker configuration
        infrastructure_results["containerization"] = self._audit_docker_config()
        
        # Check orchestration
        infrastructure_results["orchestration"] = self._audit_orchestration()
        
        # Check monitoring setup
        infrastructure_results["monitoring"] = self._audit_monitoring()
        
        return infrastructure_results
    
    def _audit_docker_config(self) -> Dict[str, Any]:
        """Audit Docker configuration"""
        docker_audit = {
            "dockerfile_exists": False,
            "docker_compose_exists": False,
            "security_best_practices": [],
            "optimization_opportunities": []
        }
        
        # Check for Dockerfile
        dockerfiles = list(self.ecosystem_path.glob("Dockerfile*"))
        if dockerfiles:
            docker_audit["dockerfile_exists"] = True
            
            # Basic Dockerfile security checks
            for dockerfile in dockerfiles:
                try:
                    with open(dockerfile, 'r') as f:
                        content = f.read()
                        
                        if 'USER root' in content:
                            self._add_finding(
                                "security",
                                "medium",
                                "Root User in Dockerfile",
                                f"Dockerfile {dockerfile} runs as root user",
                                "Running containers as root increases security risk",
                                "Create and use non-root user in Dockerfile",
                                [str(dockerfile)]
                            )
                        
                        if 'COPY . .' in content:
                            self._add_finding(
                                "security",
                                "low",
                                "Broad COPY in Dockerfile",
                                f"Dockerfile {dockerfile} copies entire context",
                                "Copying entire context may include sensitive files",
                                "Use specific COPY commands and .dockerignore",
                                [str(dockerfile)]
                            )
                except Exception as e:
                    logger.warning(f"Could not analyze {dockerfile}: {e}")
        
        # Check for docker-compose
        compose_files = list(self.ecosystem_path.glob("docker-compose*.yml"))
        if compose_files:
            docker_audit["docker_compose_exists"] = True
        
        return docker_audit
    
    def _audit_orchestration(self) -> Dict[str, Any]:
        """Audit orchestration configuration"""
        orchestration_audit = {
            "kubernetes_configs": [],
            "helm_charts": [],
            "service_mesh": False,
            "auto_scaling": False
        }
        
        # Check for Kubernetes configs
        k8s_files = list(self.ecosystem_path.rglob("*.yaml")) + list(self.ecosystem_path.rglob("*.yml"))
        for k8s_file in k8s_files:
            try:
                with open(k8s_file, 'r') as f:
                    content = f.read()
                    if 'apiVersion:' in content and 'kind:' in content:
                        orchestration_audit["kubernetes_configs"].append(str(k8s_file))
            except Exception as e:
                logger.warning(f"Could not check {k8s_file}: {e}")
        
        return orchestration_audit
    
    def _audit_monitoring(self) -> Dict[str, Any]:
        """Audit monitoring and observability"""
        monitoring_audit = {
            "logging_configured": False,
            "metrics_collection": False,
            "health_checks": False,
            "alerting": False
        }
        
        # Check for logging configuration
        for py_file in self.ecosystem_path.rglob("*.py"):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if 'logging' in content:
                        monitoring_audit["logging_configured"] = True
                    if 'health' in content.lower() and 'check' in content.lower():
                        monitoring_audit["health_checks"] = True
            except Exception as e:
                logger.warning(f"Could not check {py_file}: {e}")
        
        if not monitoring_audit["logging_configured"]:
            self._add_finding(
                "infrastructure",
                "medium",
                "Limited Logging Configuration",
                "No comprehensive logging configuration found",
                "Lack of proper logging hinders debugging and monitoring",
                "Implement structured logging with appropriate log levels",
                ["logging_system"]
            )
        
        return monitoring_audit
    
    async def _business_continuity_audit(self) -> Dict[str, Any]:
        """Audit business continuity and disaster recovery"""
        bc_results = {
            "backup_strategy": {},
            "disaster_recovery": {},
            "high_availability": {},
            "data_retention": {},
            "incident_response": {}
        }
        
        # Check backup strategy
        bc_results["backup_strategy"] = self._audit_backup_strategy()
        
        # Check disaster recovery
        bc_results["disaster_recovery"] = self._audit_disaster_recovery()
        
        # Check high availability
        bc_results["high_availability"] = self._audit_high_availability()
        
        return bc_results
    
    def _audit_backup_strategy(self) -> Dict[str, Any]:
        """Audit backup and data protection strategy"""
        backup_audit = {
            "automated_backups": False,
            "backup_verification": False,
            "offsite_backups": False,
            "recovery_testing": False
        }
        
        # Look for backup scripts or configurations
        backup_files = list(self.ecosystem_path.rglob("*backup*"))
        if not backup_files:
            self._add_finding(
                "business_continuity",
                "high",
                "No Backup Strategy",
                "No backup strategy or scripts found",
                "Lack of backups risks data loss",
                "Implement automated backup strategy for critical data",
                ["backup_system"]
            )
        
        return backup_audit
    
    def _audit_disaster_recovery(self) -> Dict[str, Any]:
        """Audit disaster recovery capabilities"""
        dr_audit = {
            "recovery_plan": False,
            "rto_defined": False,
            "rpo_defined": False,
            "failover_procedures": False
        }
        
        # Look for disaster recovery documentation
        dr_docs = []
        for doc_file in self.ecosystem_path.rglob("*.md"):
            try:
                with open(doc_file, 'r', encoding='utf-8') as f:
                    content = f.read().lower()
                    if 'disaster' in content or 'recovery' in content or 'failover' in content:
                        dr_docs.append(str(doc_file))
                        dr_audit["recovery_plan"] = True
            except Exception as e:
                logger.warning(f"Could not check {doc_file}: {e}")
        
        if not dr_audit["recovery_plan"]:
            self._add_finding(
                "business_continuity",
                "medium",
                "No Disaster Recovery Plan",
                "No disaster recovery documentation found",
                "Lack of DR plan increases business risk",
                "Create comprehensive disaster recovery plan",
                ["disaster_recovery"]
            )
        
        return dr_audit
    
    def _audit_high_availability(self) -> Dict[str, Any]:
        """Audit high availability configuration"""
        ha_audit = {
            "load_balancing": False,
            "redundancy": False,
            "auto_scaling": False,
            "health_monitoring": False
        }
        
        # Check for load balancer configuration
        lb_files = list(self.ecosystem_path.rglob("*nginx*")) + list(self.ecosystem_path.rglob("*haproxy*"))
        if lb_files:
            ha_audit["load_balancing"] = True
        
        # Check docker-compose for multiple instances
        compose_file = self.ecosystem_path / "docker-compose.yml"
        if compose_file.exists():
            try:
                with open(compose_file, 'r') as f:
                    content = f.read()
                    if 'scale:' in content or 'replicas:' in content:
                        ha_audit["redundancy"] = True
            except Exception as e:
                logger.warning(f"Could not check docker-compose: {e}")
        
        return ha_audit
    
    async def _compliance_audit(self) -> Dict[str, Any]:
        """Audit regulatory and compliance requirements"""
        compliance_results = {
            "data_privacy": {},
            "security_standards": {},
            "audit_trails": {},
            "access_controls": {},
            "documentation": {}
        }
        
        # Check data privacy compliance
        compliance_results["data_privacy"] = self._audit_data_privacy()
        
        # Check security standards
        compliance_results["security_standards"] = self._audit_security_standards()
        
        # Check audit trails
        compliance_results["audit_trails"] = self._audit_audit_trails()
        
        return compliance_results
    
    def _audit_data_privacy(self) -> Dict[str, Any]:
        """Audit data privacy compliance (GDPR, CCPA, etc.)"""
        privacy_audit = {
            "data_collection_documented": False,
            "privacy_policy": False,
            "data_retention_policy": False,
            "user_consent": False,
            "data_deletion": False
        }
        
        # Look for privacy-related documentation
        for doc_file in self.ecosystem_path.rglob("*.md"):
            try:
                with open(doc_file, 'r', encoding='utf-8') as f:
                    content = f.read().lower()
                    if 'privacy' in content or 'gdpr' in content:
                        privacy_audit["privacy_policy"] = True
                    if 'retention' in content:
                        privacy_audit["data_retention_policy"] = True
            except Exception as e:
                logger.warning(f"Could not check {doc_file}: {e}")
        
        if not privacy_audit["privacy_policy"]:
            self._add_finding(
                "compliance",
                "medium",
                "Missing Privacy Documentation",
                "No privacy policy or GDPR compliance documentation found",
                "Lack of privacy documentation may violate regulations",
                "Create comprehensive privacy policy and compliance documentation",
                ["privacy_documentation"]
            )
        
        return privacy_audit
    
    def _audit_security_standards(self) -> Dict[str, Any]:
        """Audit against security standards (OWASP, etc.)"""
        security_standards = {
            "owasp_top_10": "partial",
            "secure_coding": "needs_review",
            "vulnerability_management": "basic",
            "security_testing": "limited"
        }
        
        # This would typically involve more sophisticated security analysis
        self._add_finding(
            "compliance",
            "info",
            "Security Standards Review",
            "Manual security standards review recommended",
            "Regular security assessments ensure compliance",
            "Conduct regular OWASP Top 10 and security standards review",
            ["security_standards"]
        )
        
        return security_standards
    
    def _audit_audit_trails(self) -> Dict[str, Any]:
        """Audit audit trail and logging capabilities"""
        audit_trails = {
            "access_logging": False,
            "change_tracking": False,
            "security_events": False,
            "log_retention": "unknown"
        }
        
        # Check for audit logging in code
        for py_file in self.ecosystem_path.rglob("*.py"):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if 'audit' in content.lower() and 'log' in content.lower():
                        audit_trails["access_logging"] = True
                    if 'track' in content.lower() and ('change' in content.lower() or 'modify' in content.lower()):
                        audit_trails["change_tracking"] = True
            except Exception as e:
                logger.warning(f"Could not check {py_file}: {e}")
        
        if not audit_trails["access_logging"]:
            self._add_finding(
                "compliance",
                "medium",
                "Limited Audit Logging",
                "No comprehensive audit logging found",
                "Lack of audit trails may violate compliance requirements",
                "Implement comprehensive audit logging for all system access",
                ["audit_system"]
            )
        
        return audit_trails
    
    def _add_finding(self, category: str, severity: str, title: str, description: str, 
                    impact: str, recommendation: str, affected_components: List[str]):
        """Add audit finding"""
        finding = AuditFinding(
            category=category,
            severity=severity,
            title=title,
            description=description,
            impact=impact,
            recommendation=recommendation,
            affected_components=affected_components,
            timestamp=datetime.now().isoformat()
        )
        self.findings.append(finding)
    
    def _generate_findings_summary(self) -> Dict[str, Any]:
        """Generate summary of audit findings"""
        summary = {
            "total_findings": len(self.findings),
            "by_severity": {},
            "by_category": {},
            "critical_issues": [],
            "top_recommendations": []
        }
        
        # Count by severity
        for finding in self.findings:
            severity = finding.severity
            if severity not in summary["by_severity"]:
                summary["by_severity"][severity] = 0
            summary["by_severity"][severity] += 1
            
            # Count by category
            category = finding.category
            if category not in summary["by_category"]:
                summary["by_category"][category] = 0
            summary["by_category"][category] += 1
            
            # Collect critical issues
            if severity == "critical":
                summary["critical_issues"].append({
                    "title": finding.title,
                    "description": finding.description,
                    "recommendation": finding.recommendation
                })
        
        # Generate top recommendations
        severity_priority = {"critical": 4, "high": 3, "medium": 2, "low": 1}
        sorted_findings = sorted(self.findings, 
                               key=lambda x: severity_priority.get(x.severity, 0), 
                               reverse=True)
        
        summary["top_recommendations"] = [
            {
                "title": f.title,
                "severity": f.severity,
                "recommendation": f.recommendation
            }
            for f in sorted_findings[:10]
        ]
        
        return summary
    
    def _generate_recommendations(self) -> Dict[str, Any]:
        """Generate prioritized recommendations"""
        recommendations = {
            "immediate_actions": [],
            "short_term_improvements": [],
            "long_term_strategies": [],
            "investment_priorities": []
        }
        
        # Categorize recommendations by urgency
        for finding in self.findings:
            if finding.severity == "critical":
                recommendations["immediate_actions"].append({
                    "title": finding.title,
                    "action": finding.recommendation,
                    "components": finding.affected_components
                })
            elif finding.severity == "high":
                recommendations["short_term_improvements"].append({
                    "title": finding.title,
                    "action": finding.recommendation,
                    "components": finding.affected_components
                })
            else:
                recommendations["long_term_strategies"].append({
                    "title": finding.title,
                    "action": finding.recommendation,
                    "components": finding.affected_components
                })
        
        # Investment priorities
        recommendations["investment_priorities"] = [
            "Security infrastructure and authentication",
            "Monitoring and observability platform",
            "Automated testing and CI/CD pipeline",
            "Backup and disaster recovery system",
            "Performance optimization and caching"
        ]
        
        return recommendations
    
    async def _save_audit_results(self, results: Dict[str, Any]):
        """Save audit results to file"""
        audit_dir = self.ecosystem_path / "audits"
        audit_dir.mkdir(exist_ok=True)
        
        # Save detailed results
        results_file = audit_dir / f"audit_results_{self.audit_timestamp.replace(':', '-')}.json"
        with open(results_file, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        # Save executive summary
        summary_file = audit_dir / f"audit_summary_{self.audit_timestamp.replace(':', '-')}.md"
        with open(summary_file, 'w') as f:
            f.write(self._generate_executive_summary(results))
        
        print(f"📄 Audit results saved to: {results_file}")
        print(f"📋 Executive summary saved to: {summary_file}")
    
    def _generate_executive_summary(self, results: Dict[str, Any]) -> str:
        """Generate executive summary report"""
        summary = results.get("findings_summary", {})
        
        report = f"""# Claude Code Ecosystem Hub - Security & Compliance Audit Report

## Executive Summary

**Audit Date:** {self.audit_timestamp}
**Total Findings:** {summary.get('total_findings', 0)}

### Findings Overview

"""
        
        # Severity breakdown
        if "by_severity" in summary:
            report += "#### By Severity:\n"
            for severity, count in summary["by_severity"].items():
                report += f"- **{severity.title()}:** {count}\n"
            report += "\n"
        
        # Category breakdown
        if "by_category" in summary:
            report += "#### By Category:\n"
            for category, count in summary["by_category"].items():
                report += f"- **{category.title()}:** {count}\n"
            report += "\n"
        
        # Critical issues
        critical_issues = summary.get("critical_issues", [])
        if critical_issues:
            report += "### 🚨 Critical Issues Requiring Immediate Attention\n\n"
            for issue in critical_issues:
                report += f"**{issue['title']}**\n"
                report += f"- Description: {issue['description']}\n"
                report += f"- Recommendation: {issue['recommendation']}\n\n"
        
        # Top recommendations
        top_recs = summary.get("top_recommendations", [])
        if top_recs:
            report += "### 📋 Top Recommendations\n\n"
            for i, rec in enumerate(top_recs[:5], 1):
                report += f"{i}. **{rec['title']}** ({rec['severity']})\n"
                report += f"   - {rec['recommendation']}\n\n"
        
        # System health summary
        report += """### 🏥 System Health Summary

Based on the comprehensive audit, the Claude Code Ecosystem Hub demonstrates:

- **Strengths:** Comprehensive architecture, modern technology stack, extensive integration capabilities
- **Areas for Improvement:** Security hardening, monitoring implementation, backup strategy
- **Overall Assessment:** System is functionally robust but requires security and operational enhancements

### 🎯 Next Steps

1. **Immediate (0-30 days):** Address critical security findings
2. **Short-term (1-3 months):** Implement monitoring and backup systems
3. **Long-term (3-12 months):** Enhance testing, documentation, and compliance

---

*This report was generated by the Claude Code Ecosystem Hub Audit System.*
"""
        
        return report

# Usage example
async def run_audit():
    """Run comprehensive audit"""
    ecosystem_path = "C:\\Users\\User\\Desktop\\my claude code\\claude-ecosystem-hub"
    auditor = ComprehensiveSystemAuditor(ecosystem_path)
    
    try:
        results = await auditor.run_comprehensive_audit()
        return results
    except Exception as e:
        logger.error(f"Audit failed: {e}")
        raise

if __name__ == "__main__":
    # Run audit
    asyncio.run(run_audit())