# Production Deployment Guide

Complete guide for deploying AgentForge to production.

## 🚀 Pre-Deployment Checklist

### 1. Security Configuration

- [ ] Generate strong `SECRET_KEY` (minimum 32 characters)
- [ ] Configure CORS with specific origins (not `*`)
- [ ] Set `ENVIRONMENT=production`
- [ ] Enable HTTPS/TLS
- [ ] Configure trusted proxies
- [ ] Review and restrict `ALLOWED_HOSTS`

### 2. Environment Variables

Copy `.env.production.example` to `.env.production` and configure:

```bash
cp .env.production.example .env.production
# Edit .env.production with your values
```

**Required Variables:**
- `OPENAI_API_KEY` or `ANTHROPIC_API_KEY`
- `SUPABASE_URL`, `SUPABASE_KEY`, `SUPABASE_SERVICE_KEY`
- `SECRET_KEY` (strong, unique)
- `FRONTEND_URL`, `BACKEND_URL`
- `ENVIRONMENT=production`

### 3. Database Setup

1. Run migrations:
```bash
cd backend
alembic upgrade head
```

2. Verify database connection:
```bash
python scripts/production_check.py
```

### 4. Security Checks

Run security validation:
```bash
cd backend
python scripts/check_security.py
```

## 🐳 Docker Deployment

### Build Production Images

```bash
# Backend
cd backend
docker build -t agentforge-backend:latest .

# Frontend
cd frontend
docker build -t agentforge-frontend:latest .
```

### Run with Docker Compose

```bash
# Use production docker-compose
docker-compose -f docker-compose.prod.yml up -d
```

## ☁️ Cloud Deployment

### Railway

1. Connect your repository
2. Set environment variables in Railway dashboard
3. Deploy automatically on push

### Vercel (Frontend)

1. Connect repository
2. Set build command: `npm run build`
3. Set output directory: `.next`
4. Configure environment variables

### Render / Fly.io (Backend)

1. Create new service
2. Set build command: `pip install -r requirements.txt`
3. Set start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Configure environment variables

## 📊 Monitoring

### Health Checks

- **Liveness**: `GET /health/live` - Service is alive
- **Readiness**: `GET /health/ready` - Service can accept traffic
- **Detailed**: `GET /health/detailed` - Full health status

### Error Tracking

Configure Sentry for production error tracking:

```env
SENTRY_DSN=https://your-dsn@sentry.io/project-id
ENABLE_SENTRY=true
```

### Performance Monitoring

Access performance metrics:
- `GET /performance/metrics` - Performance statistics
- `GET /performance/cache/stats` - Cache statistics

## 🔒 Security Best Practices

1. **Never commit `.env` files**
2. **Use secrets management** (AWS Secrets Manager, HashiCorp Vault)
3. **Enable HTTPS** with valid SSL certificates
4. **Configure firewall rules** to restrict access
5. **Regular security updates** for dependencies
6. **Enable rate limiting** (already configured)
7. **Monitor for suspicious activity**

## 📈 Scaling

### Horizontal Scaling

- Use load balancer (nginx, AWS ALB)
- Multiple backend instances
- Shared database (Supabase)
- Shared cache (Redis recommended for production)

### Vertical Scaling

- Increase `WORKERS` in uvicorn
- Increase `MAX_CONNECTIONS`
- Optimize database queries

## 🔄 CI/CD Pipeline

Example GitHub Actions workflow:

```yaml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run security checks
        run: |
          cd backend
          python scripts/check_security.py
      - name: Deploy
        run: |
          # Your deployment commands
```

## 🚨 Troubleshooting

### Common Issues

1. **Database Connection Failed**
   - Check `SUPABASE_URL` and `SUPABASE_KEY`
   - Verify network connectivity
   - Check firewall rules

2. **CORS Errors**
   - Verify `FRONTEND_URL` matches actual frontend domain
   - Check CORS middleware configuration

3. **High Memory Usage**
   - Reduce `WORKERS` count
   - Enable caching
   - Optimize file processing

4. **Slow Response Times**
   - Check database query performance
   - Enable caching
   - Review API endpoint optimization

## 📝 Post-Deployment

1. **Verify health endpoints**
2. **Test critical user flows**
3. **Monitor error logs**
4. **Set up alerts** (Sentry, monitoring tools)
5. **Document deployment** for team

## 🔗 Related Documentation

- [Setup Guide](./SETUP.md)
- [Architecture](./ARCHITECTURE.md)
- [Deployment Guide](./DEPLOYMENT.md)

