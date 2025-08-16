#!/bin/bash

# Claude Code Ecosystem Hub - Health Check Script
# Comprehensive health monitoring for all services

set -e

# Configuration
DEPLOY_DIR="/opt/claude-ecosystem"
LOG_FILE="/var/log/claude-ecosystem/health-check.log"
ALERT_EMAIL=""  # Configure for email alerts
SLACK_WEBHOOK=""  # Configure for Slack alerts

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Health check results
HEALTH_STATUS=0
FAILED_CHECKS=()

# Function to log with timestamp
log_message() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" >> $LOG_FILE
}

print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
    log_message "INFO: $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
    log_message "SUCCESS: $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
    log_message "WARNING: $1"
    HEALTH_STATUS=1
    FAILED_CHECKS+=("WARNING: $1")
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
    log_message "ERROR: $1"
    HEALTH_STATUS=2
    FAILED_CHECKS+=("ERROR: $1")
}

# Function to check HTTP endpoint
check_http_endpoint() {
    local url=$1
    local service_name=$2
    local timeout=${3:-10}
    
    if curl -f -s --max-time $timeout "$url" > /dev/null 2>&1; then
        print_success "$service_name endpoint ($url) is responding"
        return 0
    else
        print_error "$service_name endpoint ($url) is not responding"
        return 1
    fi
}

# Function to check Docker container
check_docker_container() {
    local container_name=$1
    local service_name=${2:-$container_name}
    
    if docker ps --format "table {{.Names}}\t{{.Status}}" | grep -q "^$container_name.*Up"; then
        # Get container stats
        local stats=$(docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}" | grep $container_name | awk '{print $2, $3}')
        print_success "$service_name container is running ($stats)"
        return 0
    else
        print_error "$service_name container ($container_name) is not running"
        return 1
    fi
}

# Function to check database connectivity
check_database() {
    print_status "Checking database connectivity..."
    
    if docker exec ecosystem-postgres pg_isready -U ecosystem -d ecosystem_hub > /dev/null 2>&1; then
        print_success "PostgreSQL database is accessible"
        
        # Check database size and connections
        local db_info=$(docker exec ecosystem-postgres psql -U ecosystem -d ecosystem_hub -t -c "
            SELECT 
                pg_size_pretty(pg_database_size('ecosystem_hub')) as size,
                (SELECT count(*) FROM pg_stat_activity WHERE datname = 'ecosystem_hub') as connections;
        " 2>/dev/null | tr -d ' ')
        
        if [ ! -z "$db_info" ]; then
            print_success "Database info: $db_info"
        fi
        
        return 0
    else
        print_error "PostgreSQL database is not accessible"
        return 1
    fi
}

# Function to check Redis connectivity
check_redis() {
    print_status "Checking Redis connectivity..."
    
    if docker exec ecosystem-redis redis-cli ping > /dev/null 2>&1; then
        # Get Redis info
        local redis_info=$(docker exec ecosystem-redis redis-cli info memory | grep "used_memory_human" | cut -d: -f2 | tr -d '\r')
        print_success "Redis is accessible (Memory: $redis_info)"
        return 0
    else
        print_error "Redis is not accessible"
        return 1
    fi
}

# Function to check system resources
check_system_resources() {
    print_status "Checking system resources..."
    
    # Check disk space
    local disk_usage=$(df / | awk 'NR==2 {print $5}' | sed 's/%//')
    if [ $disk_usage -gt 90 ]; then
        print_error "Disk usage is critical: ${disk_usage}%"
    elif [ $disk_usage -gt 80 ]; then
        print_warning "Disk usage is high: ${disk_usage}%"
    else
        print_success "Disk usage is normal: ${disk_usage}%"
    fi
    
    # Check memory usage
    local mem_info=$(free | grep Mem)
    local total_mem=$(echo $mem_info | awk '{print $2}')
    local used_mem=$(echo $mem_info | awk '{print $3}')
    local mem_percentage=$((used_mem * 100 / total_mem))
    
    if [ $mem_percentage -gt 90 ]; then
        print_error "Memory usage is critical: ${mem_percentage}%"
    elif [ $mem_percentage -gt 80 ]; then
        print_warning "Memory usage is high: ${mem_percentage}%"
    else
        print_success "Memory usage is normal: ${mem_percentage}%"
    fi
    
    # Check CPU load
    local load_avg=$(uptime | awk -F'load average:' '{print $2}' | awk '{print $1}' | sed 's/,//')
    local cpu_cores=$(nproc)
    local load_percentage=$(echo "scale=0; $load_avg * 100 / $cpu_cores" | bc)
    
    if [ $load_percentage -gt 90 ]; then
        print_error "CPU load is critical: ${load_avg} (${load_percentage}%)"
    elif [ $load_percentage -gt 70 ]; then
        print_warning "CPU load is high: ${load_avg} (${load_percentage}%)"
    else
        print_success "CPU load is normal: ${load_avg} (${load_percentage}%)"
    fi
}

# Function to check Docker system
check_docker_system() {
    print_status "Checking Docker system health..."
    
    # Check Docker daemon
    if ! docker info > /dev/null 2>&1; then
        print_error "Docker daemon is not running"
        return 1
    fi
    
    # Check for failed containers
    local failed_containers=$(docker ps -a --filter "status=exited" --filter "status=dead" --format "{{.Names}}" | grep ecosystem | head -5)
    if [ ! -z "$failed_containers" ]; then
        print_warning "Failed containers detected: $failed_containers"
    else
        print_success "No failed containers detected"
    fi
    
    # Check Docker disk usage
    local docker_usage=$(docker system df --format "table {{.Type}}\t{{.TotalCount}}\t{{.Size}}" | grep Images | awk '{print $3}')
    if [ ! -z "$docker_usage" ]; then
        print_success "Docker disk usage: $docker_usage"
    fi
    
    return 0
}

# Function to check log files for errors
check_logs() {
    print_status "Checking recent logs for errors..."
    
    local log_dirs=("/var/log/claude-ecosystem" "$DEPLOY_DIR/logs")
    local error_count=0
    
    for log_dir in "${log_dirs[@]}"; do
        if [ -d "$log_dir" ]; then
            # Check for errors in last 10 minutes
            local recent_errors=$(find "$log_dir" -name "*.log" -mmin -10 -exec grep -l "ERROR\|CRITICAL\|FATAL" {} \; 2>/dev/null | wc -l)
            error_count=$((error_count + recent_errors))
        fi
    done
    
    if [ $error_count -gt 0 ]; then
        print_warning "Found $error_count log files with recent errors"
    else
        print_success "No recent errors found in logs"
    fi
}

# Function to check service endpoints
check_service_endpoints() {
    print_status "Checking service endpoints..."
    
    # Core service endpoints
    local endpoints=(
        "http://localhost:8000/health:Ecosystem Orchestrator"
        "http://localhost:8010:Unified Dashboard"
        "http://localhost:8001/api/health:AutoBoros.ai"
        "http://localhost:3000/api/health:Grafana"
        "http://localhost:9090/-/healthy:Prometheus"
    )
    
    for endpoint_info in "${endpoints[@]}"; do
        IFS=':' read -r url service_name <<< "$endpoint_info"
        check_http_endpoint "$url" "$service_name" 15
    done
}

# Function to check agent status
check_agent_status() {
    print_status "Checking agent status..."
    
    # Check if ecosystem orchestrator API is available
    local agent_response=$(curl -s --max-time 10 "http://localhost:8000/agents" 2>/dev/null)
    
    if [ $? -eq 0 ] && [ ! -z "$agent_response" ]; then
        # Parse JSON response to get agent count (simplified)
        local agent_count=$(echo "$agent_response" | grep -o '"agent_id"' | wc -l)
        if [ $agent_count -gt 0 ]; then
            print_success "Agent system operational with $agent_count agents"
        else
            print_warning "Agent system operational but no agents found"
        fi
    else
        print_warning "Unable to retrieve agent status"
    fi
}

# Function to check revenue tracking
check_revenue_system() {
    print_status "Checking revenue tracking system..."
    
    local revenue_response=$(curl -s --max-time 10 "http://localhost:8000/revenue/summary" 2>/dev/null)
    
    if [ $? -eq 0 ] && [ ! -z "$revenue_response" ]; then
        print_success "Revenue tracking system is operational"
    else
        print_warning "Revenue tracking system is not responding"
    fi
}

# Function to send alerts
send_alerts() {
    if [ $HEALTH_STATUS -eq 0 ]; then
        return 0  # No alerts needed
    fi
    
    local alert_message="Claude Code Ecosystem Hub Health Alert\n\nStatus: "
    
    if [ $HEALTH_STATUS -eq 1 ]; then
        alert_message+="WARNING\n"
    else
        alert_message+="CRITICAL\n"
    fi
    
    alert_message+="\nFailed Checks:\n"
    for check in "${FAILED_CHECKS[@]}"; do
        alert_message+="• $check\n"
    done
    
    alert_message+="\nTimestamp: $(date)\n"
    alert_message+="Server: $(hostname)\n"
    
    # Send email alert if configured
    if [ ! -z "$ALERT_EMAIL" ]; then
        echo -e "$alert_message" | mail -s "Ecosystem Health Alert" "$ALERT_EMAIL" 2>/dev/null || true
    fi
    
    # Send Slack alert if configured
    if [ ! -z "$SLACK_WEBHOOK" ]; then
        local slack_payload="{\"text\": \"$(echo -e "$alert_message" | sed 's/"/\\"/g')\"}"
        curl -X POST -H 'Content-type: application/json' --data "$slack_payload" "$SLACK_WEBHOOK" 2>/dev/null || true
    fi
}

# Function to generate health report
generate_health_report() {
    local report_file="/tmp/ecosystem-health-$(date +%Y%m%d_%H%M%S).txt"
    
    {
        echo "Claude Code Ecosystem Hub - Health Report"
        echo "========================================"
        echo "Generated: $(date)"
        echo "Server: $(hostname)"
        echo ""
        
        if [ $HEALTH_STATUS -eq 0 ]; then
            echo "Overall Status: HEALTHY ✓"
        elif [ $HEALTH_STATUS -eq 1 ]; then
            echo "Overall Status: WARNING ⚠"
        else
            echo "Overall Status: CRITICAL ✗"
        fi
        
        echo ""
        echo "Failed Checks:"
        if [ ${#FAILED_CHECKS[@]} -eq 0 ]; then
            echo "None"
        else
            for check in "${FAILED_CHECKS[@]}"; do
                echo "• $check"
            done
        fi
        
        echo ""
        echo "System Information:"
        echo "• Uptime: $(uptime -p)"
        echo "• Load Average: $(uptime | awk -F'load average:' '{print $2}')"
        echo "• Memory: $(free -h | grep Mem | awk '{print $3 "/" $2}')"
        echo "• Disk: $(df -h / | awk 'NR==2 {print $3 "/" $2 " (" $5 " used)"}')"
        
        echo ""
        echo "Container Status:"
        docker ps --format "table {{.Names}}\t{{.Status}}" | grep ecosystem || echo "No ecosystem containers found"
        
    } > "$report_file"
    
    echo "Health report generated: $report_file"
}

# Main health check function
main() {
    echo "🏥 Claude Code Ecosystem Hub - Health Check"
    echo "==========================================="
    echo "Started: $(date)"
    echo ""
    
    # Change to deployment directory
    if [ -d "$DEPLOY_DIR" ]; then
        cd "$DEPLOY_DIR"
    fi
    
    # Create log directory if it doesn't exist
    mkdir -p "$(dirname $LOG_FILE)"
    
    # Perform health checks
    check_docker_system
    check_system_resources
    
    # Check core containers
    check_docker_container "ecosystem-postgres" "PostgreSQL"
    check_docker_container "ecosystem-redis" "Redis"
    check_docker_container "ecosystem-orchestrator" "Ecosystem Orchestrator"
    check_docker_container "unified-dashboard" "Unified Dashboard"
    
    # Check database and cache connectivity
    check_database
    check_redis
    
    # Check service endpoints
    check_service_endpoints
    
    # Check application-specific components
    check_agent_status
    check_revenue_system
    
    # Check logs for recent errors
    check_logs
    
    echo ""
    echo "=========================================="
    
    # Display final status
    if [ $HEALTH_STATUS -eq 0 ]; then
        print_success "All health checks passed ✓"
    elif [ $HEALTH_STATUS -eq 1 ]; then
        print_warning "Health check completed with warnings ⚠"
    else
        print_error "Health check failed with critical issues ✗"
    fi
    
    echo "Completed: $(date)"
    
    # Send alerts if needed
    send_alerts
    
    # Generate detailed report if there are issues
    if [ $HEALTH_STATUS -gt 0 ]; then
        generate_health_report
    fi
    
    exit $HEALTH_STATUS
}

# Script entry point
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi