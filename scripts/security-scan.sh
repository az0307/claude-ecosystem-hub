#!/bin/bash
# AutoBoros.ai Security Scanning Script
# Comprehensive security scanning with latest tools and best practices

set -euo pipefail

# =============================================================================
# Configuration
# =============================================================================
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
REPORTS_DIR="$PROJECT_ROOT/security-reports"
DATE=$(date +%Y%m%d_%H%M%S)

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# =============================================================================
# Logging Functions
# =============================================================================
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# =============================================================================
# Setup
# =============================================================================
setup_scanning_environment() {
    log_info "🔧 Setting up security scanning environment..."
    
    # Create reports directory
    mkdir -p "$REPORTS_DIR"
    
    # Install required tools
    if ! command -v trivy &> /dev/null; then
        log_info "Installing Trivy..."
        curl -sfL https://raw.githubusercontent.com/aquasecurity/trivy/main/contrib/install.sh | sh -s -- -b /usr/local/bin
    fi
    
    if ! command -v snyk &> /dev/null; then
        log_info "Installing Snyk..."
        npm install -g snyk
    fi
    
    if ! command -v bandit &> /dev/null; then
        log_info "Installing Bandit..."
        pip install bandit
    fi
    
    if ! command -v safety &> /dev/null; then
        log_info "Installing Safety..."
        pip install safety
    fi
    
    log_success "Security scanning environment setup completed"
}

# =============================================================================
# Docker Image Scanning
# =============================================================================
scan_docker_images() {
    log_info "🐳 Scanning Docker images..."
    
    # Build the image first
    docker build -t autoboros:security-scan -f "$PROJECT_ROOT/deployment/Dockerfile.modern" "$PROJECT_ROOT"
    
    # Trivy vulnerability scan
    log_info "Running Trivy vulnerability scan..."
    trivy image --format json --output "$REPORTS_DIR/trivy-vulnerabilities-$DATE.json" autoboros:security-scan
    trivy image --format table --output "$REPORTS_DIR/trivy-vulnerabilities-$DATE.txt" autoboros:security-scan
    
    # Trivy secret scan
    log_info "Running Trivy secret scan..."
    trivy image --scanners secret --format json --output "$REPORTS_DIR/trivy-secrets-$DATE.json" autoboros:security-scan
    trivy image --scanners secret --format table --output "$REPORTS_DIR/trivy-secrets-$DATE.txt" autoboros:security-scan
    
    # Snyk container scan
    if [ -n "${SNYK_TOKEN:-}" ]; then
        log_info "Running Snyk container scan..."
        snyk container test autoboros:security-scan --json > "$REPORTS_DIR/snyk-container-$DATE.json" || true
        snyk container test autoboros:security-scan > "$REPORTS_DIR/snyk-container-$DATE.txt" || true
    else
        log_warning "SNYK_TOKEN not set. Skipping Snyk container scan."
    fi
    
    log_success "Docker image scanning completed"
}

# =============================================================================
# Code Security Scanning
# =============================================================================
scan_code_security() {
    log_info "🔍 Scanning code for security issues..."
    
    # Bandit Python security linter
    log_info "Running Bandit security linter..."
    bandit -r "$PROJECT_ROOT" -f json -o "$REPORTS_DIR/bandit-$DATE.json" || true
    bandit -r "$PROJECT_ROOT" -f txt -o "$REPORTS_DIR/bandit-$DATE.txt" || true
    
    # Safety dependency check
    log_info "Running Safety dependency check..."
    safety check --json --output "$REPORTS_DIR/safety-$DATE.json" || true
    safety check --output "$REPORTS_DIR/safety-$DATE.txt" || true
    
    # Snyk code scan
    if [ -n "${SNYK_TOKEN:-}" ]; then
        log_info "Running Snyk code scan..."
        cd "$PROJECT_ROOT"
        snyk code test --json > "$REPORTS_DIR/snyk-code-$DATE.json" || true
        snyk code test > "$REPORTS_DIR/snyk-code-$DATE.txt" || true
    else
        log_warning "SNYK_TOKEN not set. Skipping Snyk code scan."
    fi
    
    log_success "Code security scanning completed"
}

# =============================================================================
# Infrastructure Scanning
# =============================================================================
scan_infrastructure() {
    log_info "🏗️ Scanning infrastructure configuration..."
    
    # Trivy Kubernetes configuration scan
    log_info "Running Trivy Kubernetes configuration scan..."
    trivy k8s cluster --format json --output "$REPORTS_DIR/trivy-k8s-$DATE.json" || true
    trivy k8s cluster --format table --output "$REPORTS_DIR/trivy-k8s-$DATE.txt" || true
    
    # Check for security best practices in Kubernetes manifests
    log_info "Checking Kubernetes security best practices..."
    python3 << 'EOF'
import os
import json
import yaml
from pathlib import Path

def check_k8s_security(manifest_path):
    issues = []
    
    with open(manifest_path, 'r') as f:
        docs = list(yaml.safe_load_all(f))
    
    for doc in docs:
        if not doc or 'kind' not in doc:
            continue
            
        # Check for security contexts
        if doc['kind'] in ['Deployment', 'StatefulSet', 'DaemonSet']:
            spec = doc.get('spec', {})
            template = spec.get('template', {})
            pod_spec = template.get('spec', {})
            containers = pod_spec.get('containers', [])
            
            for container in containers:
                security_context = container.get('securityContext', {})
                
                # Check for privileged containers
                if security_context.get('privileged'):
                    issues.append(f"Privileged container found in {doc['metadata']['name']}")
                
                # Check for runAsUser
                if not security_context.get('runAsUser'):
                    issues.append(f"Missing runAsUser in {doc['metadata']['name']}")
                
                # Check for readOnlyRootFilesystem
                if not security_context.get('readOnlyRootFilesystem'):
                    issues.append(f"Missing readOnlyRootFilesystem in {doc['metadata']['name']}")
                
                # Check for resource limits
                resources = container.get('resources', {})
                if not resources.get('limits'):
                    issues.append(f"Missing resource limits in {doc['metadata']['name']}")
    
    return issues

# Scan all Kubernetes manifests
k8s_dir = Path("k8s")
issues = []

for manifest_file in k8s_dir.glob("*.yml"):
    issues.extend(check_k8s_security(manifest_file))

# Write results
with open(f"security-reports/k8s-security-{os.environ.get('DATE', 'unknown')}.json", 'w') as f:
    json.dump(issues, f, indent=2)

with open(f"security-reports/k8s-security-{os.environ.get('DATE', 'unknown')}.txt", 'w') as f:
    for issue in issues:
        f.write(f"SECURITY ISSUE: {issue}\n")

print(f"Found {len(issues)} security issues in Kubernetes manifests")
EOF
    
    log_success "Infrastructure scanning completed"
}

# =============================================================================
# Compliance Checking
# =============================================================================
check_compliance() {
    log_info "📋 Checking compliance standards..."
    
    # CIS Docker Benchmark
    log_info "Running CIS Docker Benchmark..."
    trivy image --scanners config --compliance cis-docker --format json --output "$REPORTS_DIR/cis-docker-$DATE.json" autoboros:security-scan || true
    trivy image --scanners config --compliance cis-docker --format table --output "$REPORTS_DIR/cis-docker-$DATE.txt" autoboros:security-scan || true
    
    # CIS Kubernetes Benchmark
    log_info "Running CIS Kubernetes Benchmark..."
    trivy k8s cluster --compliance cis-k8s --format json --output "$REPORTS_DIR/cis-k8s-$DATE.json" || true
    trivy k8s cluster --compliance cis-k8s --format table --output "$REPORTS_DIR/cis-k8s-$DATE.txt" || true
    
    log_success "Compliance checking completed"
}

# =============================================================================
# Generate Security Report
# =============================================================================
generate_security_report() {
    log_info "📊 Generating comprehensive security report..."
    
    cat > "$REPORTS_DIR/security-report-$DATE.md" << EOF
# AutoBoros.ai Security Report
Generated: $(date)
Environment: Production

## Executive Summary
This report contains the results of comprehensive security scanning performed on the AutoBoros.ai application and infrastructure.

## Scans Performed
- Docker Image Vulnerability Scanning (Trivy)
- Docker Image Secret Scanning (Trivy)
- Code Security Analysis (Bandit)
- Dependency Vulnerability Check (Safety)
- Infrastructure Security Analysis
- Compliance Checking (CIS Benchmarks)

## Report Files
- Trivy Vulnerabilities: trivy-vulnerabilities-$DATE.json
- Trivy Secrets: trivy-secrets-$DATE.json
- Bandit Results: bandit-$DATE.json
- Safety Results: safety-$DATE.json
- Kubernetes Security: k8s-security-$DATE.json
- CIS Docker: cis-docker-$DATE.json
- CIS Kubernetes: cis-k8s-$DATE.json

## Recommendations
1. Review all HIGH and CRITICAL vulnerabilities
2. Update dependencies with known vulnerabilities
3. Implement security best practices in Kubernetes manifests
4. Regular security scanning in CI/CD pipeline
5. Implement runtime security monitoring

## Next Steps
1. Address critical vulnerabilities immediately
2. Schedule regular security scans
3. Implement security policies
4. Train team on security best practices
EOF
    
    log_success "Security report generated: $REPORTS_DIR/security-report-$DATE.md"
}

# =============================================================================
# Main Execution
# =============================================================================
main() {
    log_info "🔒 Starting comprehensive security scan..."
    
    # Setup
    setup_scanning_environment
    
    # Run scans
    scan_docker_images
    scan_code_security
    scan_infrastructure
    check_compliance
    
    # Generate report
    generate_security_report
    
    log_success "🎉 Security scanning completed successfully!"
    log_info "Reports available in: $REPORTS_DIR"
    
    # Display summary
    echo ""
    log_info "📋 Scan Summary:"
    echo "  - Docker vulnerabilities: Check trivy-vulnerabilities-$DATE.txt"
    echo "  - Code security issues: Check bandit-$DATE.txt"
    echo "  - Dependency vulnerabilities: Check safety-$DATE.txt"
    echo "  - Infrastructure issues: Check k8s-security-$DATE.txt"
    echo "  - Full report: security-report-$DATE.md"
    echo ""
}

# Export DATE for use in subprocesses
export DATE

# Run main function
main "$@"