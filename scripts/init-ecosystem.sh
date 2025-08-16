#!/bin/bash

# Claude Code Ecosystem Hub - Initialization Script
# This script sets up the complete ecosystem with all integrated systems

set -e

echo "🚀 Initializing Claude Code Ecosystem Hub..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    print_status "Checking prerequisites..."
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    # Check Git
    if ! command -v git &> /dev/null; then
        print_error "Git is not installed. Please install Git first."
        exit 1
    fi
    
    # Check Python
    if ! command -v python3 &> /dev/null; then
        print_error "Python 3 is not installed. Please install Python 3 first."
        exit 1
    fi
    
    print_success "All prerequisites are installed"
}

# Create directory structure
create_directories() {
    print_status "Creating directory structure..."
    
    mkdir -p {
        config,
        logs,
        data/{redis,postgres,n8n,grafana,prometheus},
        deployment/{ssl,scripts},
        monitoring/{prometheus,grafana/{dashboards,datasources}},
        ai-film-studio/{projects,assets},
        mcp-router/tools,
        n8n-workflows/custom
    }
    
    print_success "Directory structure created"
}

# Initialize configuration files
init_config() {
    print_status "Initializing configuration files..."
    
    # Create ecosystem configuration
    cat > config/ecosystem.yaml << 'EOF'
ecosystem:
  name: "Claude Code Ecosystem Hub"
  version: "1.0.0"
  redis_url: "redis://redis:6379"
  monitoring_interval: 30

components:
  autoboros-ai:
    type: "agent_system"
    port: 8001
    health_endpoint: "/api/health"
    revenue_potential: 12000
    description: "40+ Agent Business Platform"
  
  aria-system:
    type: "agent_system"
    port: 8002
    health_endpoint: "/health"
    revenue_potential: 8000
    description: "ARIA Agent Expansion v3.2"
  
  ouroboros-foundation:
    type: "agent_system"
    port: 8003
    health_endpoint: "/api/status"
    revenue_potential: 25000
    description: "Complete Business Orchestration"
  
  ai-film-studio:
    type: "business_tool"
    port: 8004
    health_endpoint: "/status"
    revenue_potential: 15000
    description: "Video Production Pipeline"
  
  grant-engineering:
    type: "business_tool"
    port: 8005
    health_endpoint: "/health"
    revenue_potential: 25000
    description: "R&D & Tax Optimization"
  
  creator-systems:
    type: "agent_system"
    port: 8006
    health_endpoint: "/api/health"
    revenue_potential: 12000
    description: "Content Automation Platform"
EOF

    # Create environment file
    cat > .env << 'EOF'
# Claude Code Ecosystem Hub Environment Configuration

# Database Configuration
POSTGRES_PASSWORD=ecosystem_secure_pass_change_me
DATABASE_URL=postgresql://ecosystem:ecosystem_secure_pass_change_me@postgres:5432/ecosystem_hub

# Redis Configuration
REDIS_URL=redis://redis:6379

# N8N Configuration
N8N_ENCRYPTION_KEY=secure_encryption_key_change_me_please

# Monitoring Configuration
GRAFANA_PASSWORD=admin_change_me

# API Keys (Set these with your actual keys)
ANTHROPIC_API_KEY=your_claude_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
NOTION_API_KEY=your_notion_api_key_here

# System Configuration
ENVIRONMENT=production
LOG_LEVEL=INFO
EOF

    print_success "Configuration files created"
}

# Create monitoring configuration
init_monitoring() {
    print_status "Setting up monitoring configuration..."
    
    # Prometheus configuration
    cat > monitoring/prometheus.yml << 'EOF'
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'ecosystem-orchestrator'
    static_configs:
      - targets: ['ecosystem-orchestrator:8000']
  
  - job_name: 'unified-dashboard'
    static_configs:
      - targets: ['unified-dashboard:8010']
  
  - job_name: 'autoboros-ai'
    static_configs:
      - targets: ['autoboros-ai:8000']
  
  - job_name: 'aria-system'
    static_configs:
      - targets: ['aria-system:8000']
  
  - job_name: 'ouroboros-foundation'
    static_configs:
      - targets: ['ouroboros-foundation:8000']
  
  - job_name: 'ai-film-studio'
    static_configs:
      - targets: ['ai-film-studio:8000']
  
  - job_name: 'grant-engineering'
    static_configs:
      - targets: ['grant-engineering:8000']
  
  - job_name: 'creator-systems'
    static_configs:
      - targets: ['creator-systems:8000']
EOF

    # Grafana datasource configuration
    mkdir -p monitoring/grafana/datasources
    cat > monitoring/grafana/datasources/prometheus.yml << 'EOF'
apiVersion: 1

datasources:
  - name: Prometheus
    type: prometheus
    access: proxy
    url: http://prometheus:9090
    isDefault: true
EOF

    print_success "Monitoring configuration created"
}

# Create Nginx configuration
init_nginx() {
    print_status "Setting up Nginx configuration..."
    
    cat > deployment/nginx.conf << 'EOF'
events {
    worker_connections 1024;
}

http {
    upstream unified_dashboard {
        server unified-dashboard:8010;
    }
    
    upstream ecosystem_orchestrator {
        server ecosystem-orchestrator:8000;
    }
    
    upstream autoboros_ai {
        server autoboros-ai:8000;
    }
    
    upstream aria_system {
        server aria-system:8000;
    }
    
    upstream ouroboros_foundation {
        server ouroboros-foundation:8000;
    }
    
    upstream ai_film_studio {
        server ai-film-studio:8000;
    }
    
    upstream grant_engineering {
        server grant-engineering:8000;
    }
    
    upstream creator_systems {
        server creator-systems:8000;
    }
    
    server {
        listen 80;
        server_name localhost;
        
        # Main dashboard
        location / {
            proxy_pass http://unified_dashboard;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
        
        # Ecosystem orchestrator
        location /api/ {
            proxy_pass http://ecosystem_orchestrator;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
        
        # WebSocket support
        location /ws {
            proxy_pass http://unified_dashboard;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
            proxy_set_header Host $host;
            proxy_cache_bypass $http_upgrade;
        }
        
        # System-specific routes
        location /autoboros/ {
            proxy_pass http://autoboros_ai/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
        
        location /aria/ {
            proxy_pass http://aria_system/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
        
        location /ouroboros/ {
            proxy_pass http://ouroboros_foundation/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
        
        location /film-studio/ {
            proxy_pass http://ai_film_studio/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
        
        location /grants/ {
            proxy_pass http://grant_engineering/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
        
        location /creator/ {
            proxy_pass http://creator_systems/;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
    }
}
EOF

    print_success "Nginx configuration created"
}

# Create database initialization script
init_database() {
    print_status "Creating database initialization script..."
    
    cat > deployment/init.sql << 'EOF'
-- Claude Code Ecosystem Hub Database Initialization

-- Create main database if not exists
CREATE DATABASE IF NOT EXISTS ecosystem_hub;

-- Use the database
\c ecosystem_hub;

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Create tables for ecosystem management
CREATE TABLE IF NOT EXISTS systems (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) UNIQUE NOT NULL,
    type VARCHAR(100) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'inactive',
    port INTEGER,
    health_endpoint VARCHAR(255),
    revenue_potential DECIMAL(10,2),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS agents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    agent_id VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    system_name VARCHAR(255) REFERENCES systems(name),
    role VARCHAR(100) NOT NULL,
    department VARCHAR(100) NOT NULL,
    capabilities JSONB,
    tools JSONB,
    status VARCHAR(50) NOT NULL DEFAULT 'idle',
    performance_score DECIMAL(5,2) DEFAULT 0.0,
    tasks_completed INTEGER DEFAULT 0,
    revenue_generated DECIMAL(10,2) DEFAULT 0.0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS tasks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    agent_id UUID REFERENCES agents(id),
    task_type VARCHAR(100) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'pending',
    input_data JSONB,
    output_data JSONB,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS revenue_streams (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    system_name VARCHAR(255) REFERENCES systems(name),
    stream_name VARCHAR(255) NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    period VARCHAR(50) NOT NULL DEFAULT 'monthly',
    currency VARCHAR(3) NOT NULL DEFAULT 'USD',
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_agents_system ON agents(system_name);
CREATE INDEX IF NOT EXISTS idx_agents_status ON agents(status);
CREATE INDEX IF NOT EXISTS idx_tasks_agent ON tasks(agent_id);
CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);
CREATE INDEX IF NOT EXISTS idx_revenue_system ON revenue_streams(system_name);

-- Insert initial system data
INSERT INTO systems (name, type, port, health_endpoint, revenue_potential, description) VALUES
('autoboros-ai', 'agent_system', 8001, '/api/health', 12000.00, '40+ Agent Business Platform'),
('aria-system', 'agent_system', 8002, '/health', 8000.00, 'ARIA Agent Expansion v3.2'),
('ouroboros-foundation', 'agent_system', 8003, '/api/status', 25000.00, 'Complete Business Orchestration'),
('ai-film-studio', 'business_tool', 8004, '/status', 15000.00, 'Video Production Pipeline'),
('grant-engineering', 'business_tool', 8005, '/health', 25000.00, 'R&D & Tax Optimization'),
('creator-systems', 'agent_system', 8006, '/api/health', 12000.00, 'Content Automation Platform')
ON CONFLICT (name) DO NOTHING;

-- Grant permissions
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO ecosystem;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO ecosystem;
EOF

    print_success "Database initialization script created"
}

# Create startup script
create_startup_script() {
    print_status "Creating startup script..."
    
    cat > scripts/start-ecosystem.sh << 'EOF'
#!/bin/bash

echo "🚀 Starting Claude Code Ecosystem Hub..."

# Start the ecosystem
docker-compose up -d

echo "Waiting for services to start..."
sleep 30

# Check service health
echo "Checking service health..."
curl -f http://localhost:8010/health || echo "Unified Dashboard not ready yet"
curl -f http://localhost:8000/health || echo "Ecosystem Orchestrator not ready yet"

echo "🎉 Claude Code Ecosystem Hub is starting up!"
echo ""
echo "Access Points:"
echo "  • Unified Dashboard: http://localhost:8010"
echo "  • Ecosystem API: http://localhost:8000"
echo "  • AutoBoros.ai: http://localhost:8001"
echo "  • ARIA System: http://localhost:8002"
echo "  • Ouroboros Foundation: http://localhost:8003"
echo "  • AI Film Studio: http://localhost:8004"
echo "  • Grant Engineering: http://localhost:8005"
echo "  • Creator Systems: http://localhost:8006"
echo "  • N8N Workflows: http://localhost:8008"
echo "  • Notion Integration: http://localhost:8009"
echo "  • Grafana Monitoring: http://localhost:3000"
echo "  • Prometheus: http://localhost:9090"
echo ""
echo "Please wait a few minutes for all services to fully initialize."
EOF

    chmod +x scripts/start-ecosystem.sh
    chmod +x scripts/init-ecosystem.sh
    
    print_success "Startup script created"
}

# Create Docker build script
create_build_script() {
    print_status "Creating build script..."
    
    cat > scripts/build-images.sh << 'EOF'
#!/bin/bash

echo "🏗️ Building Docker images for Claude Code Ecosystem..."

# Build all Docker images
docker-compose build --parallel

echo "✅ All Docker images built successfully!"
EOF

    chmod +x scripts/build-images.sh
    
    print_success "Build script created"
}

# Main execution
main() {
    echo "🌟 Claude Code Ecosystem Hub Initialization"
    echo "=========================================="
    echo ""
    
    check_prerequisites
    create_directories
    init_config
    init_monitoring
    init_nginx
    init_database
    create_startup_script
    create_build_script
    
    echo ""
    print_success "✅ Claude Code Ecosystem Hub initialization complete!"
    echo ""
    echo "Next steps:"
    echo "1. Review and update configuration in .env file"
    echo "2. Add your API keys to .env file"
    echo "3. Run: ./scripts/build-images.sh"
    echo "4. Run: ./scripts/start-ecosystem.sh"
    echo ""
    echo "🚀 Your AI business empire awaits!"
}

# Run main function
main "$@"