#!/bin/bash
# AutoBoros.ai Production Deployment Script
# Modern, secure, and automated deployment with latest best practices

set -euo pipefail

# =============================================================================
# Configuration
# =============================================================================
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
NAMESPACE="autoboros"
ENVIRONMENT="${1:-production}"
FORCE_DEPLOY="${2:-false}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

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
# Pre-deployment Checks
# =============================================================================
check_prerequisites() {
    log_info "🔍 Checking prerequisites..."
    
    # Check if kubectl is installed
    if ! command -v kubectl &> /dev/null; then
        log_error "kubectl is not installed or not in PATH"
        exit 1
    fi
    
    # Check if helm is installed
    if ! command -v helm &> /dev/null; then
        log_warning "Helm is not installed. Some features may not work."
    fi
    
    # Check if docker is installed
    if ! command -v docker &> /dev/null; then
        log_error "Docker is not installed or not in PATH"
        exit 1
    fi
    
    # Check kubectl connection
    if ! kubectl cluster-info &> /dev/null; then
        log_error "Cannot connect to Kubernetes cluster"
        exit 1
    fi
    
    log_success "Prerequisites check passed"
}

# =============================================================================
# Environment Setup
# =============================================================================
setup_environment() {
    log_info "🔧 Setting up environment: $ENVIRONMENT"
    
    # Create namespace if it doesn't exist
    if ! kubectl get namespace "$NAMESPACE" &> /dev/null; then
        log_info "Creating namespace: $NAMESPACE"
        kubectl apply -f "$PROJECT_ROOT/k8s/namespace.yml"
    fi
    
    # Create secrets if they don't exist
    if ! kubectl get secret autoboros-secrets -n "$NAMESPACE" &> /dev/null; then
        log_warning "Secrets not found. Please create them manually or run setup-secrets.sh"
        log_info "Creating placeholder secrets..."
        kubectl apply -f "$PROJECT_ROOT/k8s/secrets.yml"
    fi
    
    # Apply configmaps
    kubectl apply -f "$PROJECT_ROOT/k8s/configmap.yml"
    
    log_success "Environment setup completed"
}

# =============================================================================
# Build and Push Images
# =============================================================================
build_and_push_images() {
    log_info "🐳 Building and pushing Docker images..."
    
    # Build the main image
    docker build -t autoboros:latest -f "$PROJECT_ROOT/deployment/Dockerfile.modern" "$PROJECT_ROOT"
    
    # Tag for registry
    docker tag autoboros:latest ghcr.io/your-org/autoboros:latest
    docker tag autoboros:latest ghcr.io/your-org/autoboros:$(git rev-parse --short HEAD)
    
    # Push to registry (if credentials are available)
    if [ -n "${DOCKER_USERNAME:-}" ] && [ -n "${DOCKER_PASSWORD:-}" ]; then
        echo "$DOCKER_PASSWORD" | docker login ghcr.io -u "$DOCKER_USERNAME" --password-stdin
        docker push ghcr.io/your-org/autoboros:latest
        docker push ghcr.io/your-org/autoboros:$(git rev-parse --short HEAD)
        log_success "Images pushed to registry"
    else
        log_warning "Docker credentials not found. Skipping image push."
    fi
}

# =============================================================================
# Database Migration
# =============================================================================
run_database_migrations() {
    log_info "🗄️ Running database migrations..."
    
    # Wait for postgres to be ready
    kubectl wait --for=condition=ready pod -l app=postgres -n "$NAMESPACE" --timeout=300s
    
    # Run migrations using a job
    cat <<EOF | kubectl apply -f -
apiVersion: batch/v1
kind: Job
metadata:
  name: db-migration-$(date +%s)
  namespace: $NAMESPACE
spec:
  template:
    spec:
      containers:
      - name: migration
        image: ghcr.io/your-org/autoboros:latest
        command: ["python", "-m", "alembic", "upgrade", "head"]
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: autoboros-secrets
              key: database-url
      restartPolicy: Never
  backoffLimit: 3
EOF
    
    # Wait for migration to complete
    kubectl wait --for=condition=complete job -l job-name=db-migration -n "$NAMESPACE" --timeout=300s
    
    log_success "Database migrations completed"
}

# =============================================================================
# Deploy Application
# =============================================================================
deploy_application() {
    log_info "🚀 Deploying application..."
    
    # Apply persistent volume claims
    kubectl apply -f "$PROJECT_ROOT/k8s/pvc.yml"
    
    # Deploy services
    kubectl apply -f "$PROJECT_ROOT/k8s/services.yml"
    
    # Deploy applications
    kubectl apply -f "$PROJECT_ROOT/k8s/deployment.yml"
    
    # Wait for deployments to be ready
    kubectl wait --for=condition=available deployment -l app=autoboros-api -n "$NAMESPACE" --timeout=300s
    kubectl wait --for=condition=available deployment -l app=postgres -n "$NAMESPACE" --timeout=300s
    kubectl wait --for=condition=available deployment -l app=redis -n "$NAMESPACE" --timeout=300s
    
    log_success "Application deployment completed"
}

# =============================================================================
# Configure Monitoring
# =============================================================================
setup_monitoring() {
    log_info "📊 Setting up monitoring..."
    
    # Deploy Prometheus
    kubectl apply -f "$PROJECT_ROOT/k8s/monitoring/prometheus.yml"
    
    # Deploy Grafana
    kubectl apply -f "$PROJECT_ROOT/k8s/monitoring/grafana.yml"
    
    # Deploy ServiceMonitor for Prometheus
    kubectl apply -f "$PROJECT_ROOT/k8s/monitoring/servicemonitor.yml"
    
    log_success "Monitoring setup completed"
}

# =============================================================================
# Configure Auto-scaling
# =============================================================================
setup_autoscaling() {
    log_info "⚖️ Setting up auto-scaling..."
    
    # Apply HPA
    kubectl apply -f "$PROJECT_ROOT/k8s/hpa.yml"
    
    # Apply VPA (if available)
    if kubectl get crd verticalpodautoscalers.autoscaling.k8s.io &> /dev/null; then
        kubectl apply -f "$PROJECT_ROOT/k8s/vpa.yml"
    else
        log_warning "VPA CRD not found. Skipping VPA setup."
    fi
    
    log_success "Auto-scaling setup completed"
}

# =============================================================================
# Health Checks
# =============================================================================
run_health_checks() {
    log_info "🏥 Running health checks..."
    
    # Check if all pods are running
    kubectl get pods -n "$NAMESPACE"
    
    # Check service endpoints
    kubectl get services -n "$NAMESPACE"
    
    # Test API endpoint
    API_SERVICE=$(kubectl get service autoboros-api-service -n "$NAMESPACE" -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
    if [ -n "$API_SERVICE" ]; then
        if curl -f "http://$API_SERVICE/api/health" &> /dev/null; then
            log_success "API health check passed"
        else
            log_error "API health check failed"
            return 1
        fi
    else
        log_warning "API service not accessible externally"
    fi
    
    log_success "Health checks completed"
}

# =============================================================================
# Cleanup
# =============================================================================
cleanup() {
    log_info "🧹 Cleaning up temporary resources..."
    
    # Delete migration jobs
    kubectl delete jobs -l job-name=db-migration -n "$NAMESPACE" --ignore-not-found=true
    
    log_success "Cleanup completed"
}

# =============================================================================
# Main Execution
# =============================================================================
main() {
    log_info "🚀 Starting AutoBoros deployment to $ENVIRONMENT"
    
    # Pre-deployment checks
    check_prerequisites
    
    # Setup environment
    setup_environment
    
    # Build and push images
    build_and_push_images
    
    # Run database migrations
    run_database_migrations
    
    # Deploy application
    deploy_application
    
    # Setup monitoring
    setup_monitoring
    
    # Setup auto-scaling
    setup_autoscaling
    
    # Run health checks
    run_health_checks
    
    # Cleanup
    cleanup
    
    log_success "🎉 Deployment completed successfully!"
    
    # Display useful information
    echo ""
    log_info "📋 Useful commands:"
    echo "  kubectl get pods -n $NAMESPACE"
    echo "  kubectl get services -n $NAMESPACE"
    echo "  kubectl logs -f deployment/autoboros-api -n $NAMESPACE"
    echo "  kubectl port-forward service/autoboros-api-service 8000:80 -n $NAMESPACE"
    echo ""
}

# =============================================================================
# Error Handling
# =============================================================================
trap cleanup EXIT

# Run main function
main "$@"