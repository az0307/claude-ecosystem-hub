# 🚀 AutoBoros.ai Deployment Guide

## Overview

This guide provides comprehensive instructions for deploying AutoBoros.ai using modern containerization and orchestration technologies.

## 📋 Prerequisites

### System Requirements
- **OS**: Linux (Ubuntu 20.04+), macOS, or Windows with WSL2
- **RAM**: Minimum 4GB, Recommended 8GB+
- **CPU**: Minimum 2 cores, Recommended 4+ cores
- **Storage**: Minimum 20GB free space
- **Network**: Internet connection for pulling images

### Required Software
- **Docker**: 24.0+ with BuildKit support
- **Docker Compose**: 2.20+
- **Git**: 2.30+
- **Make**: 4.0+ (optional, for convenience commands)

### Optional Software
- **Kubernetes**: 1.25+ (for K8s deployment)
- **kubectl**: 1.25+
- **Helm**: 3.10+ (for K8s package management)

## 🏗️ Architecture

### Production Stack
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Nginx         │    │   AutoBoros     │    │   PostgreSQL    │
│   (Reverse      │◄──►│   API           │◄──►│   Database      │
│   Proxy)        │    │   (FastAPI)     │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Prometheus    │    │   Redis         │    │   Elasticsearch │
│   (Monitoring)  │    │   (Cache)       │    │   (Logging)     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Grafana       │    │   Workers       │    │   Kibana        │
│   (Dashboards)  │    │   (Background)  │    │   (Log UI)      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🚀 Quick Start

### 1. Clone Repository
```bash
git clone https://github.com/autoboros/autoboros.git
cd autoboros
```

### 2. Environment Setup
```bash
# Copy environment template
cp .env.example .env

# Edit configuration
nano .env
```

### 3. Development Environment
```bash
# Start development environment
make dev

# Or manually
docker-compose -f docker-compose.dev.yml up --build -d
```

### 4. Production Environment
```bash
# Start production environment
make prod

# Or manually
docker-compose up --build -d
```

## 🔧 Configuration

### Environment Variables

#### Core Application
```bash
ENVIRONMENT=production
LOG_LEVEL=INFO
SECRET_KEY=your-super-secret-key
JWT_SECRET=your-jwt-secret
```

#### Database
```bash
POSTGRES_DB=autoboros
POSTGRES_USER=autoboros
POSTGRES_PASSWORD=your-secure-password
DATABASE_URL=postgresql://autoboros:password@postgres:5432/autoboros
```

#### Redis
```bash
REDIS_URL=redis://redis:6379/0
```

#### API Keys
```bash
OPENAI_API_KEY=your-openai-key
ANTHROPIC_API_KEY=your-anthropic-key
STRIPE_SECRET_KEY=your-stripe-key
TELEGRAM_BOT_TOKEN=your-telegram-token
```

### Docker Compose Configuration

#### Production Override
Create `docker-compose.override.yml` for production-specific settings:

```yaml
version: '3.9'
services:
  autoboros-api:
    environment:
      - ENVIRONMENT=production
      - LOG_LEVEL=WARNING
    deploy:
      resources:
        limits:
          cpus: '4.0'
          memory: 4G
        reservations:
          cpus: '2.0'
          memory: 2G
```

## 🐳 Docker Deployment

### Single Host Deployment

#### 1. Basic Production
```bash
# Build and start
docker-compose up --build -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

#### 2. With Custom Configuration
```bash
# Use custom compose file
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# Scale services
docker-compose up --scale autoboros-worker=3 -d
```

#### 3. Health Checks
```bash
# Check API health
curl http://localhost:8000/api/health

# Check all services
make health
```

### Multi-Host Deployment

#### 1. Docker Swarm
```bash
# Initialize swarm
docker swarm init

# Deploy stack
docker stack deploy -c docker-compose.yml autoboros

# Check status
docker stack services autoboros
```

#### 2. Docker Swarm with Secrets
```bash
# Create secrets
echo "your-db-password" | docker secret create db_password -
echo "your-redis-password" | docker secret create redis_password -

# Deploy with secrets
docker stack deploy -c docker-compose.swarm.yml autoboros
```

## ☸️ Kubernetes Deployment

### Prerequisites
- Kubernetes cluster (1.25+)
- kubectl configured
- Helm (optional)

### 1. Basic K8s Deployment
```bash
# Create namespace and resources
kubectl apply -f k8s/namespace.yml
kubectl apply -f k8s/configmap.yml
kubectl apply -f k8s/secrets.yml
kubectl apply -f k8s/deployment.yml
kubectl apply -f k8s/services.yml
kubectl apply -f k8s/ingress.yml
kubectl apply -f k8s/hpa.yml

# Check status
kubectl get pods -n autoboros
```

### 2. With Helm
```bash
# Add repository
helm repo add autoboros https://charts.autoboros.ai
helm repo update

# Install
helm install autoboros autoboros/autoboros \
  --namespace autoboros \
  --create-namespace \
  --set image.tag=latest \
  --set ingress.enabled=true \
  --set ingress.hosts[0].host=autoboros.example.com
```

### 3. Production K8s Configuration
```bash
# Use production values
helm install autoboros autoboros/autoboros \
  --namespace autoboros \
  --create-namespace \
  --values k8s/values-production.yaml
```

## 🔒 Security Configuration

### 1. SSL/TLS Setup
```bash
# Generate self-signed certificate (development)
openssl req -x509 -newkey rsa:4096 -keyout key.pem -out cert.pem -days 365 -nodes

# Copy to deployment directory
cp cert.pem deployment/ssl/
cp key.pem deployment/ssl/
```

### 2. Secrets Management
```bash
# Create Kubernetes secrets
kubectl create secret generic autoboros-secrets \
  --from-literal=secret-key=your-secret-key \
  --from-literal=jwt-secret=your-jwt-secret \
  --from-literal=openai-api-key=your-openai-key

# Or use external secret management
# (HashiCorp Vault, AWS Secrets Manager, etc.)
```

### 3. Network Policies
```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: autoboros-network-policy
  namespace: autoboros
spec:
  podSelector:
    matchLabels:
      app.kubernetes.io/name: autoboros-api
  policyTypes:
  - Ingress
  - Egress
  ingress:
  - from:
    - namespaceSelector:
        matchLabels:
          name: ingress-nginx
    ports:
    - protocol: TCP
      port: 8000
```

## 📊 Monitoring Setup

### 1. Prometheus Configuration
```yaml
# deployment/prometheus.yml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'autoboros-api'
    static_configs:
      - targets: ['autoboros-api:8000']
```

### 2. Grafana Dashboards
```bash
# Import dashboards
kubectl apply -f k8s/grafana-dashboards.yml

# Or manually import from deployment/grafana/dashboards/
```

### 3. Alerting Rules
```yaml
# deployment/rules/autoboros-alerts.yml
groups:
  - name: autoboros.health
    rules:
      - alert: AutoBorosAPIDown
        expr: up{job="autoboros-api"} == 0
        for: 1m
        labels:
          severity: critical
```

## 🔄 CI/CD Pipeline

### 1. GitHub Actions
```yaml
# .github/workflows/ci-cd.yml
name: CI/CD Pipeline
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Run tests
        run: make test
```

### 2. GitLab CI
```yaml
# .gitlab-ci.yml
stages:
  - test
  - build
  - deploy

test:
  stage: test
  script:
    - make test

build:
  stage: build
  script:
    - make build
```

### 3. Jenkins Pipeline
```groovy
// Jenkinsfile
pipeline {
    agent any
    stages {
        stage('Test') {
            steps {
                sh 'make test'
            }
        }
        stage('Build') {
            steps {
                sh 'make build'
            }
        }
        stage('Deploy') {
            steps {
                sh 'make deploy'
            }
        }
    }
}
```

## 🚨 Troubleshooting

### Common Issues

#### 1. Container Won't Start
```bash
# Check logs
docker-compose logs autoboros-api

# Check resource usage
docker stats

# Check configuration
docker-compose config
```

#### 2. Database Connection Issues
```bash
# Check database status
docker-compose exec postgres pg_isready -U autoboros

# Check connection string
echo $DATABASE_URL

# Test connection
docker-compose exec autoboros-api python -c "import psycopg2; print('DB OK')"
```

#### 3. Redis Connection Issues
```bash
# Check Redis status
docker-compose exec redis redis-cli ping

# Check Redis logs
docker-compose logs redis
```

#### 4. Memory Issues
```bash
# Check memory usage
docker stats

# Increase memory limits in docker-compose.yml
services:
  autoboros-api:
    deploy:
      resources:
        limits:
          memory: 4G
```

### Performance Optimization

#### 1. Database Optimization
```sql
-- Add indexes
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_tasks_status ON tasks(status);

-- Analyze tables
ANALYZE users;
ANALYZE tasks;
```

#### 2. Redis Optimization
```bash
# Redis configuration
maxmemory 1gb
maxmemory-policy allkeys-lru
```

#### 3. Application Optimization
```python
# Use connection pooling
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=30
)
```

## 📈 Scaling

### Horizontal Scaling
```bash
# Scale API replicas
docker-compose up --scale autoboros-api=5 -d

# Scale workers
docker-compose up --scale autoboros-worker=10 -d
```

### Vertical Scaling
```yaml
# Increase resource limits
services:
  autoboros-api:
    deploy:
      resources:
        limits:
          cpus: '8.0'
          memory: 16G
```

### Auto-scaling (Kubernetes)
```yaml
# HPA configuration
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: autoboros-api-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: autoboros-api
  minReplicas: 3
  maxReplicas: 20
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

## 🔄 Backup and Recovery

### Database Backup
```bash
# Create backup
docker-compose exec postgres pg_dump -U autoboros autoboros > backup_$(date +%Y%m%d_%H%M%S).sql

# Restore backup
docker-compose exec -T postgres psql -U autoboros autoboros < backup_20240101_120000.sql
```

### Volume Backup
```bash
# Backup volumes
docker run --rm -v autoboros_postgres_data:/data -v $(pwd):/backup alpine tar czf /backup/postgres_backup.tar.gz -C /data .
```

### Configuration Backup
```bash
# Backup configuration
tar czf config_backup.tar.gz .env docker-compose.yml k8s/
```

## 📚 Additional Resources

### Documentation
- [Docker Documentation](https://docs.docker.com/)
- [Kubernetes Documentation](https://kubernetes.io/docs/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

### Monitoring
- [Prometheus Documentation](https://prometheus.io/docs/)
- [Grafana Documentation](https://grafana.com/docs/)

### Security
- [OWASP Docker Security](https://owasp.org/www-project-docker-security/)
- [Kubernetes Security](https://kubernetes.io/docs/concepts/security/)

## 🆘 Support

### Getting Help
- **Issues**: [GitHub Issues](https://github.com/autoboros/autoboros/issues)
- **Discussions**: [GitHub Discussions](https://github.com/autoboros/autoboros/discussions)
- **Documentation**: [AutoBoros Docs](https://docs.autoboros.ai)

### Community
- **Discord**: [AutoBoros Discord](https://discord.gg/autoboros)
- **Telegram**: [AutoBoros Telegram](https://t.me/autoboros)
- **Twitter**: [@AutoBorosAI](https://twitter.com/AutoBorosAI)

---

**Happy Deploying! 🚀**