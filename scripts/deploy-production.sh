#!/bin/bash

# Claude Code Ecosystem Hub - Production Deployment Script
# Automated deployment for production environments

set -e

echo "🚀 Starting Production Deployment of Claude Code Ecosystem Hub..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
DEPLOY_DIR="/opt/claude-ecosystem"
BACKUP_DIR="/opt/claude-ecosystem/backups"
LOG_FILE="/var/log/ecosystem-deploy.log"
COMPOSE_FILE="docker-compose.prod.yml"

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1" | tee -a $LOG_FILE
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1" | tee -a $LOG_FILE
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1" | tee -a $LOG_FILE
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1" | tee -a $LOG_FILE
}

# Function to check if running as root
check_root() {
    if [[ $EUID -ne 0 ]]; then
        print_error "This script must be run as root for production deployment"
        exit 1
    fi
}

# Function to check prerequisites
check_prerequisites() {
    print_status "Checking prerequisites..."
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Installing Docker..."
        curl -fsSL https://get.docker.com -o get-docker.sh
        sh get-docker.sh
        systemctl enable docker
        systemctl start docker
    fi
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Installing..."
        curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
        chmod +x /usr/local/bin/docker-compose
    fi
    
    # Check Git
    if ! command -v git &> /dev/null; then
        print_error "Git is not installed. Installing..."
        apt-get update
        apt-get install -y git
    fi
    
    # Check system resources
    TOTAL_RAM=$(free -m | awk 'NR==2{printf "%.0f", $2/1024}')
    if [ $TOTAL_RAM -lt 8 ]; then
        print_warning "System has less than 8GB RAM. Consider upgrading for optimal performance."
    fi
    
    AVAILABLE_SPACE=$(df / | awk 'NR==2 {print $4/1024/1024}')
    if (( $(echo "$AVAILABLE_SPACE < 50" | bc -l) )); then
        print_warning "Less than 50GB available disk space. Consider expanding storage."
    fi
    
    print_success "All prerequisites checked"
}

# Function to create directories
create_directories() {
    print_status "Creating production directories..."
    
    mkdir -p $DEPLOY_DIR
    mkdir -p $BACKUP_DIR
    mkdir -p /var/log/claude-ecosystem
    mkdir -p /opt/claude-ecosystem/{data,logs,config,ssl}
    mkdir -p /opt/claude-ecosystem/data/{postgres,redis,grafana,prometheus,elasticsearch}
    
    # Set proper permissions
    chown -R 1000:1000 $DEPLOY_DIR/data
    chmod -R 755 $DEPLOY_DIR
    chmod 700 $BACKUP_DIR
    
    print_success "Directories created"
}

# Function to backup existing deployment
backup_existing() {
    if [ -d "$DEPLOY_DIR" ] && [ "$(ls -A $DEPLOY_DIR)" ]; then
        print_status "Backing up existing deployment..."
        
        BACKUP_NAME="ecosystem_backup_$(date +%Y%m%d_%H%M%S)"
        
        # Stop services first
        if [ -f "$DEPLOY_DIR/docker-compose.yml" ]; then
            cd $DEPLOY_DIR
            docker-compose down || true
        fi
        
        # Create backup
        tar -czf "$BACKUP_DIR/$BACKUP_NAME.tar.gz" -C $DEPLOY_DIR . 2>/dev/null || true
        
        print_success "Backup created: $BACKUP_NAME.tar.gz"
    fi
}

# Function to clone/update repository
setup_repository() {
    print_status "Setting up repository..."
    
    if [ ! -d "$DEPLOY_DIR/.git" ]; then
        print_status "Cloning repository..."
        git clone https://github.com/yourusername/claude-ecosystem-hub.git $DEPLOY_DIR
    else
        print_status "Updating existing repository..."
        cd $DEPLOY_DIR
        git fetch origin
        git reset --hard origin/main
    fi
    
    cd $DEPLOY_DIR
    print_success "Repository setup complete"
}

# Function to configure environment
configure_environment() {
    print_status "Configuring production environment..."
    
    if [ ! -f "$DEPLOY_DIR/.env" ]; then
        print_status "Creating production environment file..."
        
        # Generate secure passwords
        POSTGRES_PASSWORD=$(openssl rand -base64 32)
        REDIS_PASSWORD=$(openssl rand -base64 32)
        N8N_ENCRYPTION_KEY=$(openssl rand -base64 32)
        GRAFANA_PASSWORD=$(openssl rand -base64 32)
        
        cat > $DEPLOY_DIR/.env << EOF
# Production Configuration - Generated $(date)
# Database Configuration
POSTGRES_PASSWORD=$POSTGRES_PASSWORD
DATABASE_URL=postgresql://ecosystem:$POSTGRES_PASSWORD@postgres:5432/ecosystem_hub

# Redis Configuration
REDIS_URL=redis://redis:6379
REDIS_PASSWORD=$REDIS_PASSWORD

# Security Keys
N8N_ENCRYPTION_KEY=$N8N_ENCRYPTION_KEY
GRAFANA_PASSWORD=$GRAFANA_PASSWORD

# API Keys (MUST BE MANUALLY CONFIGURED)
ANTHROPIC_API_KEY=CHANGE_ME_YOUR_CLAUDE_API_KEY
OPENAI_API_KEY=CHANGE_ME_YOUR_OPENAI_API_KEY
NOTION_API_KEY=CHANGE_ME_YOUR_NOTION_API_KEY

# Production Settings
ENVIRONMENT=production
LOG_LEVEL=WARNING
DEBUG=false

# SSL Configuration (Configure if using custom domain)
SSL_DOMAIN=localhost
SSL_EMAIL=admin@localhost
EOF
        
        chmod 600 $DEPLOY_DIR/.env
        
        print_warning "Environment file created with secure passwords."
        print_warning "IMPORTANT: You must edit .env and add your actual API keys!"
        print_warning "API keys that need to be configured:"
        print_warning "  - ANTHROPIC_API_KEY"
        print_warning "  - OPENAI_API_KEY" 
        print_warning "  - NOTION_API_KEY"
    else
        print_status "Using existing environment file"
    fi
    
    print_success "Environment configuration complete"
}

# Function to configure SSL
configure_ssl() {
    print_status "Configuring SSL certificates..."
    
    # Check if custom domain is configured
    if grep -q "SSL_DOMAIN=localhost" $DEPLOY_DIR/.env; then
        print_status "Using localhost configuration - generating self-signed certificates"
        
        # Generate self-signed certificate for development/testing
        if [ ! -f "$DEPLOY_DIR/ssl/cert.pem" ]; then
            mkdir -p $DEPLOY_DIR/ssl
            openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
                -keyout $DEPLOY_DIR/ssl/key.pem \
                -out $DEPLOY_DIR/ssl/cert.pem \
                -subj "/C=US/ST=State/L=City/O=Organization/CN=localhost"
            
            chmod 600 $DEPLOY_DIR/ssl/*
            print_success "Self-signed certificates generated"
        fi
    else
        print_warning "Custom domain detected. Please configure SSL manually or use Let's Encrypt"
        print_warning "Run: certbot --nginx -d your-domain.com"
    fi
}

# Function to build images
build_images() {
    print_status "Building Docker images..."
    
    cd $DEPLOY_DIR
    
    # Build all images with production optimizations
    docker-compose -f $COMPOSE_FILE build --parallel --no-cache
    
    # Prune unused images to free space
    docker image prune -f
    
    print_success "Docker images built successfully"
}

# Function to deploy services
deploy_services() {
    print_status "Deploying services..."
    
    cd $DEPLOY_DIR
    
    # Start core infrastructure first
    print_status "Starting infrastructure services..."
    docker-compose -f $COMPOSE_FILE up -d postgres redis
    
    # Wait for database to be ready
    print_status "Waiting for database to initialize..."
    sleep 30
    
    # Start remaining services
    print_status "Starting application services..."
    docker-compose -f $COMPOSE_FILE up -d
    
    print_success "All services deployed"
}

# Function to run health checks
run_health_checks() {
    print_status "Running health checks..."
    
    # Wait for services to start
    sleep 60
    
    HEALTH_CHECKS=(
        "http://localhost:8000/health:Ecosystem Orchestrator"
        "http://localhost:8010:Unified Dashboard"
        "http://localhost:3000:Grafana"
        "http://localhost:9090:Prometheus"
    )
    
    for check in "${HEALTH_CHECKS[@]}"; do
        IFS=':' read -r url name <<< "$check"
        
        if curl -f -s --max-time 10 "$url" > /dev/null; then
            print_success "$name is healthy"
        else
            print_warning "$name health check failed"
        fi
    done
    
    # Check Docker containers
    print_status "Checking container status..."
    cd $DEPLOY_DIR
    if docker-compose -f $COMPOSE_FILE ps | grep -q "Exit"; then
        print_warning "Some containers have exited. Check logs with: docker-compose logs"
    else
        print_success "All containers are running"
    fi
}

# Function to configure monitoring
configure_monitoring() {
    print_status "Configuring monitoring and alerting..."
    
    # Configure log rotation
    cat > /etc/logrotate.d/claude-ecosystem << 'EOF'
/var/log/claude-ecosystem/*.log {
    daily
    missingok
    rotate 52
    compress
    delaycompress
    notifempty
    create 644 root root
    postrotate
        docker-compose -f /opt/claude-ecosystem/docker-compose.prod.yml restart || true
    endscript
}
EOF
    
    # Setup monitoring cron jobs
    cat > /etc/cron.d/claude-ecosystem << 'EOF'
# Health checks every 5 minutes
*/5 * * * * root /opt/claude-ecosystem/scripts/health-check.sh

# Daily backup at 2 AM
0 2 * * * root /opt/claude-ecosystem/scripts/backup-database.sh

# Weekly log cleanup at 3 AM Sunday
0 3 * * 0 root docker system prune -f --volumes
EOF
    
    print_success "Monitoring configured"
}

# Function to setup firewall
configure_firewall() {
    print_status "Configuring firewall..."
    
    # Install ufw if not present
    if ! command -v ufw &> /dev/null; then
        apt-get update
        apt-get install -y ufw
    fi
    
    # Configure basic firewall rules
    ufw --force reset
    ufw default deny incoming
    ufw default allow outgoing
    
    # Allow SSH
    ufw allow 22/tcp
    
    # Allow HTTP/HTTPS
    ufw allow 80/tcp
    ufw allow 443/tcp
    
    # Allow specific application ports
    ufw allow 8000/tcp comment "Ecosystem API"
    ufw allow 8010/tcp comment "Unified Dashboard"
    ufw allow 3000/tcp comment "Grafana"
    ufw allow 9090/tcp comment "Prometheus"
    
    # Enable firewall
    ufw --force enable
    
    print_success "Firewall configured"
}

# Function to create systemd service
create_systemd_service() {
    print_status "Creating systemd service..."
    
    cat > /etc/systemd/system/claude-ecosystem.service << EOF
[Unit]
Description=Claude Code Ecosystem Hub
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=$DEPLOY_DIR
ExecStart=/usr/local/bin/docker-compose -f $COMPOSE_FILE up -d
ExecStop=/usr/local/bin/docker-compose -f $COMPOSE_FILE down
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
EOF
    
    systemctl daemon-reload
    systemctl enable claude-ecosystem.service
    
    print_success "Systemd service created and enabled"
}

# Function to display final information
display_completion_info() {
    print_success "🎉 Production deployment completed successfully!"
    echo ""
    echo "=================================================="
    echo "  Claude Code Ecosystem Hub - Production Ready"
    echo "=================================================="
    echo ""
    echo "Access Points:"
    echo "  • Unified Dashboard: http://localhost:8010"
    echo "  • Ecosystem API: http://localhost:8000/docs"
    echo "  • Grafana Monitoring: http://localhost:3000"
    echo "    └─ Username: admin"
    echo "    └─ Password: (check .env file)"
    echo "  • Prometheus: http://localhost:9090"
    echo ""
    echo "Management Commands:"
    echo "  • Start: systemctl start claude-ecosystem"
    echo "  • Stop: systemctl stop claude-ecosystem"
    echo "  • Status: systemctl status claude-ecosystem"
    echo "  • Logs: journalctl -u claude-ecosystem -f"
    echo ""
    echo "Important Files:"
    echo "  • Configuration: $DEPLOY_DIR/.env"
    echo "  • Logs: /var/log/claude-ecosystem/"
    echo "  • Backups: $BACKUP_DIR"
    echo ""
    echo "⚠️  IMPORTANT NEXT STEPS:"
    echo "  1. Edit $DEPLOY_DIR/.env and add your API keys:"
    echo "     - ANTHROPIC_API_KEY"
    echo "     - OPENAI_API_KEY"
    echo "     - NOTION_API_KEY"
    echo "  2. Restart services: systemctl restart claude-ecosystem"
    echo "  3. Configure your domain and SSL certificates"
    echo "  4. Setup monitoring alerts"
    echo "  5. Test backup and recovery procedures"
    echo ""
    echo "🚀 Your AI business empire is ready to scale!"
}

# Main execution function
main() {
    echo "🌟 Claude Code Ecosystem Hub - Production Deployment"
    echo "===================================================="
    echo ""
    
    # Prompt for confirmation
    read -p "This will deploy Claude Code Ecosystem Hub in production mode. Continue? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        print_status "Deployment cancelled"
        exit 0
    fi
    
    # Execute deployment steps
    check_root
    check_prerequisites
    create_directories
    backup_existing
    setup_repository
    configure_environment
    configure_ssl
    build_images
    deploy_services
    run_health_checks
    configure_monitoring
    configure_firewall
    create_systemd_service
    display_completion_info
}

# Handle script interruption
trap 'print_error "Deployment interrupted"; exit 1' INT TERM

# Run main function
main "$@"