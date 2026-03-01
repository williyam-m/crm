# 🚀 Deployment Guide

## Table of Contents
- [Development Setup](#development-setup)
- [Docker Deployment](#docker-deployment)
- [Production Deployment](#production-deployment)
- [Environment Configuration](#environment-configuration)
- [SSL/TLS Setup](#ssltls-setup)
- [Monitoring](#monitoring)
- [Backup Strategy](#backup-strategy)
- [Scaling](#scaling)

---

## Development Setup

### Prerequisites
- Python 3.12+
- Node.js 20+
- PostgreSQL 16
- Redis 7

### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Configure environment
cp ../.env.example ../.env
# Edit .env with your local settings

# Database setup
python manage.py migrate
python manage.py seed_data
python manage.py createsuperuser

# Start server
python manage.py runserver
# Or for WebSocket support:
daphne -b 0.0.0.0 -p 8000 config.asgi:application
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### Celery Worker (for async tasks)
```bash
cd backend
celery -A config.celery worker --loglevel=info
```

### Celery Beat (for scheduled tasks)
```bash
cd backend
celery -A config.celery beat --loglevel=info --scheduler django_celery_beat.schedulers:DatabaseScheduler
```

---

## Docker Deployment

### Quick Start
```bash
# Copy env file
cp .env.example .env

# Build and start
docker compose up --build -d

# Check status
docker compose ps

# View logs
docker compose logs -f
```

### Services
| Service | Internal Port | External Port |
|---------|---------------|---------------|
| PostgreSQL | 5432 | 5432 |
| Redis | 6379 | 6379 |
| Django (Daphne) | 8000 | 8000 |
| Celery Worker | — | — |
| Celery Beat | — | — |
| React (Vite) | 3000 | 3000 |

### Common Commands
```bash
# Run migrations
docker compose exec backend python manage.py migrate

# Create superuser
docker compose exec backend python manage.py createsuperuser

# Seed demo data
docker compose exec backend python manage.py seed_data

# Open Django shell
docker compose exec backend python manage.py shell

# Open PostgreSQL shell
docker compose exec db psql -U crm_user -d crm_db

# View celery logs
docker compose logs -f celery_worker
```

---

## Production Deployment

### Architecture
```
                    Internet
                       │
                   ┌───▼───┐
                   │ Nginx │ (SSL termination, static files)
                   └───┬───┘
                       │
         ┌─────────────┼─────────────┐
         │             │             │
    ┌────▼────┐  ┌─────▼─────┐  ┌───▼───┐
    │ Django  │  │ Django    │  │ React │
    │ Worker 1│  │ Worker 2  │  │ SPA   │
    └────┬────┘  └─────┬─────┘  └───────┘
         │             │
    ┌────▼─────────────▼────┐
    │    PostgreSQL (RDS)    │
    │    Redis (ElastiCache) │
    └───────────────────────┘
```

### Production Checklist

- [ ] Set `DJANGO_DEBUG=False`
- [ ] Generate secure `DJANGO_SECRET_KEY`
- [ ] Configure proper `DJANGO_ALLOWED_HOSTS`
- [ ] Set up SSL/TLS certificates
- [ ] Configure database backups
- [ ] Set up monitoring and alerting
- [ ] Configure log aggregation
- [ ] Set proper CORS origins
- [ ] Enable rate limiting
- [ ] Configure email backend (SMTP)
- [ ] Set up CDN for static assets
- [ ] Configure Redis persistence
- [ ] Set up health checks

### Environment Variables (Production)
```bash
DJANGO_SECRET_KEY=<generated-64-char-hex>
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=crm.yourdomain.com
DATABASE_ENGINE=postgresql
DB_NAME=crm_production
DB_USER=crm_prod_user
DB_PASSWORD=<strong-password>
DB_HOST=your-rds-endpoint.amazonaws.com
DB_PORT=5432
REDIS_URL=redis://your-redis-endpoint:6379
CORS_ALLOWED_ORIGINS=https://crm.yourdomain.com
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.sendgrid.net
```

---

## SSL/TLS Setup

### Let's Encrypt with Certbot
```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d crm.yourdomain.com

# Auto-renewal (cron)
0 12 * * * /usr/bin/certbot renew --quiet
```

### Nginx SSL Configuration
```nginx
server {
    listen 443 ssl http2;
    server_name crm.yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/crm.yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/crm.yourdomain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # ... proxy config ...
}

server {
    listen 80;
    server_name crm.yourdomain.com;
    return 301 https://$server_name$request_uri;
}
```

---

## Monitoring

### Health Check Endpoint
```bash
curl http://localhost:8000/api/v1/health/
```

### Recommended Tools
| Tool | Purpose |
|------|---------|
| **Sentry** | Error tracking |
| **Prometheus + Grafana** | Metrics & dashboards |
| **ELK Stack** | Log aggregation |
| **Uptime Robot** | Uptime monitoring |
| **pgAdmin** | Database management |

### Key Metrics to Monitor
- API response times (p50, p95, p99)
- Error rates (4xx, 5xx)
- Database query performance
- Redis memory usage
- Celery task queue depth
- WebSocket connection count
- CPU, memory, disk usage

---

## Backup Strategy

### PostgreSQL
```bash
# Daily backup
pg_dump -h localhost -U crm_user -d crm_db > backup_$(date +%Y%m%d).sql

# Restore
psql -h localhost -U crm_user -d crm_db < backup_20240101.sql
```

### Automated Backups (Docker)
```bash
# Add to crontab
0 2 * * * docker compose exec -T db pg_dump -U crm_user crm_db | gzip > /backups/crm_$(date +\%Y\%m\%d).sql.gz
```

### Redis
- Enable Redis persistence (RDB snapshots + AOF)
- Back up `/data/dump.rdb` periodically

---

## Scaling

### Horizontal Scaling

**Application Servers:**
```yaml
# docker-compose.prod.yml
backend:
  deploy:
    replicas: 3
```

**Celery Workers:**
```yaml
celery_worker:
  deploy:
    replicas: 4
  command: celery -A config.celery worker --concurrency=8
```

### Database Scaling
1. **Read Replicas** — Route read queries to replicas
2. **Connection Pooling** — Use PgBouncer
3. **Table Partitioning** — Partition large tables by `organization_id`

### Caching Scaling
1. **Redis Cluster** — For high availability
2. **Redis Sentinel** — For automatic failover
3. **Application Cache** — Cache frequently accessed data

### CDN
- Serve static assets (JS, CSS, images) via CloudFront/CloudFlare
- Set appropriate cache headers (see Nginx config)
