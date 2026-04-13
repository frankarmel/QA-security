# Deployment Guide

## Architecture Overview

```
┌─────────────┐
│  OWASP ZAP  │ (Port 8080)
│   Daemon    │
└──────┬──────┘
       │ REST API
       ↓
┌─────────────────┐         ┌──────────────┐
│  FastAPI App    │◄────────│ PostgreSQL   │
│  (Port 8000)    │         │   Database   │
└────────┬────────┘         └──────────────┘
         │ REST API
         ↓
┌─────────────────┐
│  Next.js App    │
│  (Port 3000)    │
└─────────────────┘
```

## Local Network Deployment

### Option 1: Docker Compose (Recommended)

```bash
docker-compose up -d
```

This starts:
- PostgreSQL on port 5432
- FastAPI on port 8000
- Next.js on port 3000
- OWASP ZAP on port 8080

### Option 2: Native Installation

All components run on the same machine:

```bash
# Terminal 1: PostgreSQL (must run first)
postgres -D /usr/local/var/postgres

# Terminal 2: Backend
cd backend && uvicorn main:app --host 0.0.0.0 --port 8000

# Terminal 3: Frontend
pnpm dev

# Terminal 4: ZAP
docker run -p 8080:8080 owasp/zap2docker-stable
```

### Option 3: On Different Machines (Same Network)

If components are on different machines:

```
Machine A: PostgreSQL + FastAPI
  - DATABASE_URL=postgresql://localhost:5432/qa_security
  - NEXT_PUBLIC_BACKEND_URL=http://192.168.1.10:8000

Machine B: Next.js Frontend
  - NEXT_PUBLIC_BACKEND_URL=http://192.168.1.10:8000
  
Machine C: OWASP ZAP
  - ZAP_URL=http://192.168.1.30:8080
```

Update firewall rules to allow traffic.

## Docker Deployment

### Build Images

```bash
# Backend
docker build -t qa-platform-backend -f docker/Dockerfile.backend .

# Frontend  
docker build -t qa-platform-frontend -f docker/Dockerfile.frontend .
```

### Docker Compose

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: qa_security
      POSTGRES_PASSWORD: secure_password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5

  backend:
    build:
      context: .
      dockerfile: docker/Dockerfile.backend
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql+asyncpg://postgres:secure_password@postgres:5432/qa_security
      SECRET_KEY: ${SECRET_KEY}
      ENCRYPTION_KEY: ${ENCRYPTION_KEY}
      ZAP_URL: http://zap:8080
    depends_on:
      postgres:
        condition: service_healthy
    volumes:
      - ./backend:/app/backend

  frontend:
    build:
      context: .
      dockerfile: docker/Dockerfile.frontend
    ports:
      - "3000:3000"
    environment:
      NEXT_PUBLIC_BACKEND_URL: http://backend:8000
    depends_on:
      - backend

  zap:
    image: owasp/zap2docker-stable
    ports:
      - "8080:8080"
    command: zap.sh -cmd -port 8080 -host 0.0.0.0

volumes:
  postgres_data:
```

### Run with Docker Compose

```bash
# Create .env file
cp .env.example .env
# Edit with production values

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Production Considerations

### Security

1. **Use HTTPS**
   - Frontend: CloudFlare, Let's Encrypt
   - Backend: Reverse proxy with SSL (nginx)

2. **Environment Variables**
   - Never commit .env
   - Use secrets management (Vault, AWS Secrets, etc.)
   - Rotate keys regularly

3. **Database**
   - Enable SSL connections
   - Use strong passwords
   - Regular backups
   - Restrict network access

4. **API Security**
   - Enable rate limiting
   - Add request validation
   - Use API keys for external access
   - Implement DDoS protection

### Performance

1. **Caching**
   - Add Redis for session cache
   - Cache API responses
   - CDN for static assets

2. **Database**
   - Add proper indexes
   - Optimize slow queries
   - Consider read replicas for heavy loads

3. **Monitoring**
   - Add logging (ELK stack, Datadog, etc.)
   - Monitor resource usage
   - Alert on errors

## Kubernetes Deployment

### Helm Chart Structure

```
helm/
├── Chart.yaml
├── values.yaml
├── templates/
│   ├── backend-deployment.yaml
│   ├── frontend-deployment.yaml
│   ├── postgres-statefulset.yaml
│   ├── zap-deployment.yaml
│   ├── services.yaml
│   └── ingress.yaml
```

### Deploy to Kubernetes

```bash
# Create namespace
kubectl create namespace qa-platform

# Deploy
helm install qa-platform ./helm \
  -n qa-platform \
  --set-string postgresql.password=secure_password \
  --set-string backend.secretKey=your-secret-key

# Verify
kubectl get pods -n qa-platform
kubectl get svc -n qa-platform
```

## Monitoring & Logging

### Backend Logs

```bash
# Docker
docker logs qa-platform-backend

# Local
tail -f backend.log
```

### Frontend Logs

```bash
# Docker
docker logs qa-platform-frontend

# Browser console
F12 → Console tab
```

### Database Monitoring

```bash
# Connect and check
psql -h localhost -U postgres -d qa_security

# Check active connections
SELECT * FROM pg_stat_activity;

# Check table sizes
SELECT schemaname, tablename, pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename))
FROM pg_tables WHERE schemaname NOT IN ('pg_catalog', 'information_schema')
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
```

## Backup & Recovery

### Database Backup

```bash
# Full backup
pg_dump qa_security > backup.sql

# Compressed backup
pg_dump -F c qa_security > backup.dump

# Scheduled backup (cron)
0 2 * * * pg_dump qa_security > /backups/qa_security_$(date +\%Y\%m\%d).sql
```

### Database Restore

```bash
# From SQL backup
psql qa_security < backup.sql

# From compressed backup
pg_restore -d qa_security backup.dump
```

## Scaling

### Horizontal Scaling

1. **Backend (Multiple instances)**
   - Deploy multiple FastAPI containers
   - Use load balancer (nginx, HAProxy)
   - Share PostgreSQL database

2. **Frontend (Multiple instances)**
   - Deploy multiple Next.js containers
   - Use CDN for static assets
   - Load balance via nginx

3. **Database**
   - Primary-replica setup
   - Connection pooling (PgBouncer)
   - Sharding for very large datasets

### Vertical Scaling

- Increase CPU/RAM for containers
- Optimize database queries
- Add caching layer

## Maintenance

### Regular Tasks

- Weekly: Database backups
- Monthly: Review logs and errors
- Quarterly: Security updates
- Annually: Capacity planning

### Updates

```bash
# Update dependencies
pip install --upgrade -e pyproject.toml
pnpm update

# Update Docker images
docker pull postgres:15
docker pull owasp/zap2docker-stable

# Restart services
docker-compose restart
```

## Troubleshooting

### Services won't start

```bash
# Check logs
docker-compose logs

# Verify database connection
docker-compose exec backend python -c "import asyncio; from app.db.database import init_db; asyncio.run(init_db())"

# Restart from scratch
docker-compose down -v
docker-compose up --build
```

### High latency

```bash
# Check database performance
docker-compose exec postgres pg_stat_statements
```

### Memory issues

```bash
# Check container usage
docker stats

# Increase limits in docker-compose.yml
# memory: 2gb
# memory_reservation: 1gb
```

## Cost Optimization

1. **Cloud Deployment**
   - Use managed PostgreSQL (RDS, Cloud SQL)
   - Use serverless for frontend (Vercel, Netlify)
   - Container registry (ECR, GCR)

2. **Resource Limits**
   - Set appropriate memory limits
   - Use autoscaling based on demand
   - Schedule scans during off-peak hours

3. **Monitoring Costs**
   - Use free tier services
   - Aggregate logs to reduce storage
   - Clean up old scan results
