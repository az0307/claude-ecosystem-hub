# Claude Code Ecosystem Hub - Production Deployment Guide

## Overview

This guide provides comprehensive instructions for deploying the Claude Code Ecosystem Hub in production environments. The platform supports multiple deployment strategies including Docker Compose, Kubernetes, and cloud-native deployments.

## Prerequisites

### System Requirements
- **CPU**: Minimum 8 cores, Recommended 16+ cores
- **RAM**: Minimum 16GB, Recommended 32GB+
- **Storage**: Minimum 100GB SSD, Recommended 500GB+ NVMe
- **Network**: Stable internet connection with sufficient bandwidth

### Software Dependencies
- Docker Engine 20.10+
- Docker Compose 2.0+
- Git 2.30+
- Node.js 18+ (for development)
- Python 3.11+

### Infrastructure Requirements
- PostgreSQL 15+ (can be containerized)
- Redis 7+ (can be containerized)
- SSL Certificate (for HTTPS)
- Domain name (for production)

## Quick Start Deployment

### 1. Clone and Setup

```bash
# Clone the repository
git clone <repository-url>
cd claude-ecosystem-hub

# Make scripts executable
chmod +x scripts/*.sh

# Run initialization script
./scripts/init-ecosystem.sh
```

### 2. Environment Configuration

```bash
# Copy and edit environment file
cp .env.example .env

# Edit configuration
nano .env
```

**Required Environment Variables**:
```env
# Database Configuration
POSTGRES_PASSWORD=your_secure_password_here
DATABASE_URL=postgresql://ecosystem:your_secure_password_here@postgres:5432/ecosystem_hub

# Redis Configuration
REDIS_URL=redis://redis:6379

# API Keys
ANTHROPIC_API_KEY=your_claude_api_key
OPENAI_API_KEY=your_openai_api_key
NOTION_API_KEY=your_notion_api_key

# Security
N8N_ENCRYPTION_KEY=your_32_character_encryption_key
GRAFANA_PASSWORD=your_grafana_admin_password

# System Configuration
ENVIRONMENT=production
LOG_LEVEL=INFO
```

### 3. Build and Deploy

```bash
# Build all Docker images
./scripts/build-images.sh

# Start the ecosystem
./scripts/start-ecosystem.sh
```

### 4. Verify Deployment

Access the following endpoints to verify successful deployment:

- **Unified Dashboard**: http://localhost:8010
- **Ecosystem API**: http://localhost:8000/docs
- **AutoBoros.ai**: http://localhost:8001
- **Grafana Monitoring**: http://localhost:3000 (admin/your_password)
- **Prometheus**: http://localhost:9090

## Production Deployment Options

## Option 1: Docker Compose (Recommended for Single Server)

### Complete Production Setup

```bash
# Create production directory
mkdir -p /opt/claude-ecosystem
cd /opt/claude-ecosystem

# Clone repository
git clone <repository-url> .

# Create production environment file
cat > .env << 'EOF'
# Production Configuration
POSTGRES_PASSWORD=YOUR_SECURE_POSTGRES_PASSWORD
DATABASE_URL=postgresql://ecosystem:YOUR_SECURE_POSTGRES_PASSWORD@postgres:5432/ecosystem_hub
REDIS_URL=redis://redis:6379

# API Keys (Replace with actual keys)
ANTHROPIC_API_KEY=your_actual_claude_api_key
OPENAI_API_KEY=your_actual_openai_api_key
NOTION_API_KEY=your_actual_notion_api_key

# Security
N8N_ENCRYPTION_KEY=your_32_char_encryption_key_here
GRAFANA_PASSWORD=your_secure_grafana_password

# SSL Configuration
SSL_DOMAIN=your-domain.com
SSL_EMAIL=admin@your-domain.com

# Production Settings
ENVIRONMENT=production
LOG_LEVEL=WARNING
DEBUG=false
EOF

# Set proper permissions
chmod 600 .env

# Build and deploy
docker-compose -f docker-compose.prod.yml up -d --build
```

### Production Docker Compose File

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  ecosystem-orchestrator:
    build: 
      context: .
      dockerfile: deployment/Dockerfile
    container_name: ecosystem-orchestrator
    restart: unless-stopped
    environment:
      - ENVIRONMENT=production
      - DATABASE_URL=${DATABASE_URL}
      - REDIS_URL=${REDIS_URL}
      - LOG_LEVEL=${LOG_LEVEL}
    depends_on:
      - postgres
      - redis
    volumes:
      - ./logs:/app/logs
      - ./data:/app/data
    networks:
      - ecosystem-network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  unified-dashboard:
    build:
      context: ./unified-dashboard
      dockerfile: ../deployment/Dockerfile.dashboard
    container_name: unified-dashboard
    restart: unless-stopped
    ports:
      - "8010:8010"
    environment:
      - ENVIRONMENT=production
    depends_on:
      - ecosystem-orchestrator
    networks:
      - ecosystem-network

  postgres:
    image: postgres:15-alpine
    container_name: ecosystem-postgres
    restart: unless-stopped
    environment:
      - POSTGRES_DB=ecosystem_hub
      - POSTGRES_USER=ecosystem
      - POSTGRES_PASSWORD=${POSTGRES_PASSWORD}
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./deployment/init.sql:/docker-entrypoint-initdb.d/init.sql
      - ./backups:/backups
    networks:
      - ecosystem-network

  redis:
    image: redis:7-alpine
    container_name: ecosystem-redis
    restart: unless-stopped
    command: redis-server --appendonly yes --requirepass ${REDIS_PASSWORD}
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
      - ./deployment/redis.conf:/usr/local/etc/redis/redis.conf
    networks:
      - ecosystem-network

  nginx:
    image: nginx:alpine
    container_name: ecosystem-nginx
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./deployment/nginx.prod.conf:/etc/nginx/nginx.conf
      - ./deployment/ssl:/etc/nginx/ssl
      - ./web/static:/usr/share/nginx/html/static
      - ./logs/nginx:/var/log/nginx
    depends_on:
      - unified-dashboard
      - ecosystem-orchestrator
    networks:
      - ecosystem-network

networks:
  ecosystem-network:
    driver: bridge

volumes:
  postgres_data:
    driver: local
  redis_data:
    driver: local
```

## Option 2: Kubernetes Deployment

### Kubernetes Manifests

Create deployment manifests in `k8s/` directory:

**Namespace** (`k8s/namespace.yaml`):
```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: claude-ecosystem
  labels:
    name: claude-ecosystem
```

**ConfigMap** (`k8s/configmap.yaml`):
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: ecosystem-config
  namespace: claude-ecosystem
data:
  LOG_LEVEL: "INFO"
  ENVIRONMENT: "production"
  REDIS_URL: "redis://redis-service:6379"
  DATABASE_URL: "postgresql://ecosystem:password@postgres-service:5432/ecosystem_hub"
```

**Deployment** (`k8s/ecosystem-deployment.yaml`):
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ecosystem-orchestrator
  namespace: claude-ecosystem
spec:
  replicas: 3
  selector:
    matchLabels:
      app: ecosystem-orchestrator
  template:
    metadata:
      labels:
        app: ecosystem-orchestrator
    spec:
      containers:
      - name: orchestrator
        image: claude-ecosystem/orchestrator:latest
        ports:
        - containerPort: 8000
        envFrom:
        - configMapRef:
            name: ecosystem-config
        - secretRef:
            name: ecosystem-secrets
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
```

**Service** (`k8s/service.yaml`):
```yaml
apiVersion: v1
kind: Service
metadata:
  name: ecosystem-service
  namespace: claude-ecosystem
spec:
  selector:
    app: ecosystem-orchestrator
  ports:
  - port: 8000
    targetPort: 8000
  type: ClusterIP
```

**Ingress** (`k8s/ingress.yaml`):
```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: ecosystem-ingress
  namespace: claude-ecosystem
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
spec:
  tls:
  - hosts:
    - your-domain.com
    secretName: ecosystem-tls
  rules:
  - host: your-domain.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: unified-dashboard-service
            port:
              number: 8010
      - path: /api
        pathType: Prefix
        backend:
          service:
            name: ecosystem-service
            port:
              number: 8000
```

### Deploy to Kubernetes

```bash
# Apply all manifests
kubectl apply -f k8s/

# Check deployment status
kubectl get pods -n claude-ecosystem

# Check services
kubectl get services -n claude-ecosystem

# View logs
kubectl logs -f deployment/ecosystem-orchestrator -n claude-ecosystem
```

## Option 3: Cloud Provider Deployments

### AWS ECS Deployment

**Task Definition** (`aws/task-definition.json`):
```json
{
  "family": "claude-ecosystem",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "2048",
  "memory": "4096",
  "executionRoleArn": "arn:aws:iam::ACCOUNT:role/ecsTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::ACCOUNT:role/ecsTaskRole",
  "containerDefinitions": [
    {
      "name": "ecosystem-orchestrator",
      "image": "your-account.dkr.ecr.region.amazonaws.com/claude-ecosystem:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "ENVIRONMENT",
          "value": "production"
        }
      ],
      "secrets": [
        {
          "name": "DATABASE_URL",
          "valueFrom": "arn:aws:secretsmanager:region:account:secret:ecosystem/database"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/claude-ecosystem",
          "awslogs-region": "us-west-2",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

### Google Cloud Run Deployment

```bash
# Build and push to Container Registry
gcloud builds submit --tag gcr.io/PROJECT-ID/claude-ecosystem

# Deploy to Cloud Run
gcloud run deploy claude-ecosystem \
  --image gcr.io/PROJECT-ID/claude-ecosystem \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars ENVIRONMENT=production \
  --set-env-vars DATABASE_URL=postgresql://... \
  --memory 4Gi \
  --cpu 2 \
  --concurrency 80 \
  --max-instances 10
```

## SSL/TLS Configuration

### Automatic SSL with Let's Encrypt

```bash
# Install Certbot
sudo apt-get update
sudo apt-get install certbot python3-certbot-nginx

# Generate SSL certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

### Manual SSL Configuration

```nginx
server {
    listen 443 ssl http2;
    server_name your-domain.com;
    
    ssl_certificate /etc/nginx/ssl/cert.pem;
    ssl_certificate_key /etc/nginx/ssl/key.pem;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
    ssl_prefer_server_ciphers off;
    
    location / {
        proxy_pass http://unified-dashboard:8010;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## Monitoring and Logging

### Prometheus Configuration

Create `monitoring/prometheus.yml`:
```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'ecosystem-orchestrator'
    static_configs:
      - targets: ['ecosystem-orchestrator:8000']
    metrics_path: /metrics
    scrape_interval: 30s

  - job_name: 'unified-dashboard'
    static_configs:
      - targets: ['unified-dashboard:8010']
    metrics_path: /metrics
    scrape_interval: 30s

  - job_name: 'postgres'
    static_configs:
      - targets: ['postgres-exporter:9187']

  - job_name: 'redis'
    static_configs:
      - targets: ['redis-exporter:9121']
```

### Log Aggregation

Configure centralized logging with ELK stack:

```yaml
# In docker-compose.yml
elasticsearch:
  image: docker.elastic.co/elasticsearch/elasticsearch:8.11.0
  environment:
    - discovery.type=single-node
    - "ES_JAVA_OPTS=-Xms2g -Xmx2g"
  volumes:
    - elasticsearch_data:/usr/share/elasticsearch/data

logstash:
  image: docker.elastic.co/logstash/logstash:8.11.0
  volumes:
    - ./monitoring/logstash.conf:/usr/share/logstash/pipeline/logstash.conf
    - ./logs:/logs:ro

kibana:
  image: docker.elastic.co/kibana/kibana:8.11.0
  environment:
    - ELASTICSEARCH_HOSTS=http://elasticsearch:9200
  ports:
    - "5601:5601"
```

## Backup and Disaster Recovery

### Database Backup Script

Create `scripts/backup-database.sh`:
```bash
#!/bin/bash

BACKUP_DIR="/backups"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="ecosystem_backup_$DATE.sql"

# Create backup
docker exec ecosystem-postgres pg_dump -U ecosystem ecosystem_hub > "$BACKUP_DIR/$BACKUP_FILE"

# Compress backup
gzip "$BACKUP_DIR/$BACKUP_FILE"

# Clean old backups (keep last 30 days)
find $BACKUP_DIR -name "ecosystem_backup_*.sql.gz" -mtime +30 -delete

echo "Backup completed: $BACKUP_FILE.gz"
```

### Automated Backup Cron

```bash
# Add to crontab
0 2 * * * /opt/claude-ecosystem/scripts/backup-database.sh
```

### Disaster Recovery Plan

1. **Database Recovery**:
   ```bash
   # Restore from backup
   gunzip -c /backups/ecosystem_backup_YYYYMMDD_HHMMSS.sql.gz | \
   docker exec -i ecosystem-postgres psql -U ecosystem ecosystem_hub
   ```

2. **Configuration Recovery**:
   - Store `.env` files in secure backup location
   - Version control all configuration files
   - Document manual configuration steps

3. **Data Recovery**:
   - Regular snapshots of persistent volumes
   - Offsite backup storage
   - Automated recovery testing

## Security Hardening

### Container Security

```yaml
# Security-hardened service configuration
ecosystem-orchestrator:
  # ... other config ...
  security_opt:
    - no-new-privileges:true
  read_only: true
  tmpfs:
    - /tmp
  user: "1000:1000"
  cap_drop:
    - ALL
  cap_add:
    - NET_BIND_SERVICE
```

### Network Security

```yaml
# Custom network with restricted access
networks:
  ecosystem-internal:
    driver: bridge
    internal: true
  ecosystem-external:
    driver: bridge
```

### Secrets Management

```bash
# Use Docker secrets for sensitive data
echo "secret_password" | docker secret create db_password -

# Reference in compose file
services:
  postgres:
    secrets:
      - db_password
    environment:
      - POSTGRES_PASSWORD_FILE=/run/secrets/db_password
```

## Performance Optimization

### Resource Allocation

```yaml
# Optimized resource limits
ecosystem-orchestrator:
  deploy:
    resources:
      limits:
        cpus: '2.0'
        memory: 4G
      reservations:
        cpus: '1.0'
        memory: 2G
    restart_policy:
      condition: on-failure
      delay: 5s
      max_attempts: 3
```

### Database Optimization

```sql
-- PostgreSQL optimization
ALTER SYSTEM SET shared_buffers = '256MB';
ALTER SYSTEM SET effective_cache_size = '1GB';
ALTER SYSTEM SET work_mem = '64MB';
ALTER SYSTEM SET maintenance_work_mem = '256MB';
SELECT pg_reload_conf();
```

### Redis Optimization

```conf
# redis.conf optimizations
maxmemory 512mb
maxmemory-policy allkeys-lru
save 900 1
save 300 10
save 60 10000
```

## Troubleshooting

### Common Issues

1. **Service Won't Start**:
   ```bash
   # Check logs
   docker-compose logs ecosystem-orchestrator
   
   # Check health
   docker-compose ps
   ```

2. **Database Connection Issues**:
   ```bash
   # Test database connectivity
   docker exec ecosystem-postgres psql -U ecosystem -d ecosystem_hub -c "SELECT 1;"
   ```

3. **Memory Issues**:
   ```bash
   # Monitor resource usage
   docker stats
   
   # Check system resources
   free -h
   df -h
   ```

### Health Checks

```bash
#!/bin/bash
# health-check.sh

# Check all services
services=("ecosystem-orchestrator" "unified-dashboard" "postgres" "redis")

for service in "${services[@]}"; do
    if docker-compose ps $service | grep -q "Up"; then
        echo "✓ $service is running"
    else
        echo "✗ $service is down"
    fi
done

# Check API endpoints
endpoints=(
    "http://localhost:8000/health"
    "http://localhost:8010/api/ecosystem/status"
)

for endpoint in "${endpoints[@]}"; do
    if curl -f -s "$endpoint" > /dev/null; then
        echo "✓ $endpoint is responding"
    else
        echo "✗ $endpoint is not responding"
    fi
done
```

## Maintenance

### Regular Maintenance Tasks

1. **Weekly**:
   - Review system logs
   - Check disk space
   - Monitor performance metrics
   - Verify backup integrity

2. **Monthly**:
   - Update Docker images
   - Review security configurations
   - Optimize database performance
   - Test disaster recovery procedures

3. **Quarterly**:
   - Security audit
   - Performance benchmarking
   - Capacity planning review
   - Documentation updates

This comprehensive deployment guide provides everything needed to successfully deploy and maintain the Claude Code Ecosystem Hub in production environments.