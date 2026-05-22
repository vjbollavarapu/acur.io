# Acurio Deployment Guide

This guide covers the complete deployment setup for the Acurio application, including backend and frontend deployment strategies.

## Table of Contents

1. [Backend Deployment](#backend-deployment)
2. [Frontend Deployment](#frontend-deployment)
3. [Environment Configuration](#environment-configuration)
4. [CI/CD Pipeline](#cicd-pipeline)
5. [Monitoring and Maintenance](#monitoring-and-maintenance)

## Backend Deployment

### Docker Compose Production Setup

The backend is deployed using Docker Compose with the following services:

- **Nginx**: Reverse proxy and SSL termination
- **Django**: Application server (Gunicorn)
- **PostgreSQL**: Database
- **Redis**: Cache and message broker
- **Celery**: Background task processing
- **Celery Beat**: Scheduled task processing

### Prerequisites

1. **Server Requirements**:
   - Ubuntu 20.04+ or similar Linux distribution
   - Docker and Docker Compose installed
   - SSL certificates (Let's Encrypt recommended)
   - Domain name configured

2. **Environment Variables**:
   ```bash
   # Copy the example environment file
   cp env.prod.example .env.prod
   
   # Edit with your actual values
   nano .env.prod
   ```

### Deployment Steps

1. **Clone Repository**:
   ```bash
   git clone <repository-url> acurio
   cd acurio
   ```

2. **Configure Environment**:
   ```bash
   # Set up environment variables
   cp env.prod.example .env.prod
   nano .env.prod
   ```

3. **Deploy with Docker Compose**:
   ```bash
   # Start all services
   docker-compose -f docker-compose.prod.yml up -d
   
   # Check service status
   docker-compose -f docker-compose.prod.yml ps
   
   # View logs
   docker-compose -f docker-compose.prod.yml logs -f
   ```

4. **Run Initial Setup**:
   ```bash
   # Create superuser
   docker-compose -f docker-compose.prod.yml exec backend python manage.py createsuperuser
   
   # Collect static files
   docker-compose -f docker-compose.prod.yml exec backend python manage.py collectstatic --noinput
   
   # Run migrations
   docker-compose -f docker-compose.prod.yml exec backend python manage.py migrate
   ```

### SSL Configuration

1. **Generate SSL Certificates** (using Let's Encrypt):
   ```bash
   # Install Certbot
   sudo apt install certbot
   
   # Generate certificates
   sudo certbot certonly --standalone -d yourdomain.com -d www.yourdomain.com
   
   # Copy certificates to nginx directory
   sudo cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem nginx/ssl/cert.pem
   sudo cp /etc/letsencrypt/live/yourdomain.com/privkey.pem nginx/ssl/key.pem
   ```

2. **Update Nginx Configuration**:
   - Update `nginx/nginx.conf` with your domain name
   - Ensure SSL paths are correct

### Database Backup

Set up automated database backups:

```bash
# Create backup script
cat > backup.sh << 'EOF'
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
docker-compose -f docker-compose.prod.yml exec -T db pg_dump -U postgres acurio_prod > backup_$DATE.sql
gzip backup_$DATE.sql
# Upload to cloud storage or keep locally
EOF

chmod +x backup.sh

# Add to crontab for daily backups
echo "0 2 * * * /path/to/backup.sh" | crontab -
```

## Frontend Deployment

### Vercel Deployment

The frontend is deployed to Vercel for optimal performance and global CDN distribution.

### Prerequisites

1. **Vercel Account**: Sign up at [vercel.com](https://vercel.com)
2. **GitHub Integration**: Connect your GitHub repository
3. **Environment Variables**: Configure in Vercel dashboard

### Deployment Steps

1. **Connect Repository**:
   - Go to Vercel dashboard
   - Click "New Project"
   - Import your GitHub repository
   - Select the `frontend` folder as root directory

2. **Configure Build Settings**:
   ```json
   {
     "buildCommand": "npm run build",
     "outputDirectory": ".next",
     "installCommand": "npm ci",
     "framework": "nextjs"
   }
   ```

3. **Set Environment Variables**:
   ```
   NEXT_PUBLIC_API_URL=https://api.yourdomain.com
   NEXT_PUBLIC_APP_NAME=Acurio
   ```

4. **Deploy**:
   - Vercel automatically deploys on every push to main branch
   - Custom domains can be configured in project settings

### Alternative: Docker Deployment

For self-hosted frontend deployment:

```dockerfile
# Dockerfile for frontend
FROM node:18-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/.next /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

## Environment Configuration

### Backend Environment Variables

```bash
# Django Settings
DEBUG=False
SECRET_KEY=your-super-secret-key-here
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
POSTGRES_DB=acurio_prod
POSTGRES_PASSWORD=your-secure-postgres-password

# Redis
REDIS_URL=redis://redis:6379/0

# Stripe
STRIPE_SECRET_KEY=sk_live_your_stripe_secret_key
STRIPE_PUBLISHABLE_KEY=pk_live_your_stripe_publishable_key
STRIPE_WEBHOOK_SECRET=whsec_your_webhook_secret

# Email
EMAIL_HOST=smtp.your-provider.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@yourdomain.com
EMAIL_HOST_PASSWORD=your-email-password
EMAIL_USE_TLS=True

# AI Services
OPENAI_API_KEY=your-openai-api-key
ANTHROPIC_API_KEY=your-anthropic-api-key

# Monitoring
SENTRY_DSN=your-sentry-dsn
```

### Frontend Environment Variables

```bash
# API Configuration
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
NEXT_PUBLIC_APP_NAME=Acurio

# Analytics
NEXT_PUBLIC_GA_ID=your-google-analytics-id

# Feature Flags
NEXT_PUBLIC_ENABLE_ANALYTICS=true
NEXT_PUBLIC_ENABLE_CHAT=true
```

## CI/CD Pipeline

### GitHub Actions

The project includes comprehensive CI/CD pipelines:

1. **Backend CI/CD** (`.github/workflows/backend-ci.yml`):
   - Runs tests with pytest
   - Builds Docker image
   - Deploys to production server

2. **Frontend CI/CD** (`.github/workflows/frontend-ci.yml`):
   - Runs linting and type checking
   - Builds application
   - Runs Cypress tests
   - Deploys to Vercel
   - Runs Lighthouse performance tests

### Required Secrets

Configure these secrets in your GitHub repository:

```
# Docker Hub
DOCKER_USERNAME=your-docker-username
DOCKER_PASSWORD=your-docker-password

# Vercel
VERCEL_TOKEN=your-vercel-token
VERCEL_ORG_ID=your-vercel-org-id
VERCEL_PROJECT_ID=your-vercel-project-id

# Cypress
CYPRESS_RECORD_KEY=your-cypress-record-key

# Production Server
PRODUCTION_HOST=your-server-ip
PRODUCTION_USER=your-server-user
PRODUCTION_SSH_KEY=your-ssh-private-key
```

## Monitoring and Maintenance

### Health Checks

1. **Backend Health Check**:
   ```bash
   curl https://api.yourdomain.com/health/
   ```

2. **Frontend Health Check**:
   ```bash
   curl https://yourdomain.com/health-check
   ```

### Log Monitoring

1. **Docker Logs**:
   ```bash
   # View all logs
   docker-compose -f docker-compose.prod.yml logs -f
   
   # View specific service logs
   docker-compose -f docker-compose.prod.yml logs -f backend
   ```

2. **Nginx Logs**:
   ```bash
   # Access logs
   docker-compose -f docker-compose.prod.yml exec nginx tail -f /var/log/nginx/access.log
   
   # Error logs
   docker-compose -f docker-compose.prod.yml exec nginx tail -f /var/log/nginx/error.log
   ```

### Performance Monitoring

1. **Database Performance**:
   ```bash
   # Connect to database
   docker-compose -f docker-compose.prod.yml exec db psql -U postgres -d acurio_prod
   
   # Check slow queries
   SELECT query, mean_time, calls FROM pg_stat_statements ORDER BY mean_time DESC LIMIT 10;
   ```

2. **Application Performance**:
   - Use Django Debug Toolbar in development
   - Monitor with Sentry for production errors
   - Use Vercel Analytics for frontend performance

### Updates and Maintenance

1. **Application Updates**:
   ```bash
   # Pull latest changes
   git pull origin main
   
   # Rebuild and restart services
   docker-compose -f docker-compose.prod.yml down
   docker-compose -f docker-compose.prod.yml up -d --build
   
   # Run migrations
   docker-compose -f docker-compose.prod.yml exec backend python manage.py migrate
   ```

2. **SSL Certificate Renewal**:
   ```bash
   # Renew certificates
   sudo certbot renew
   
   # Copy new certificates
   sudo cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem nginx/ssl/cert.pem
   sudo cp /etc/letsencrypt/live/yourdomain.com/privkey.pem nginx/ssl/key.pem
   
   # Restart nginx
   docker-compose -f docker-compose.prod.yml restart nginx
   ```

### Backup Strategy

1. **Database Backups**:
   - Daily automated backups
   - Weekly full backups
   - Monthly archive backups

2. **Application Backups**:
   - Code repository (Git)
   - Environment configuration
   - SSL certificates
   - Static files and media

3. **Disaster Recovery**:
   - Document recovery procedures
   - Test backup restoration
   - Maintain off-site backups

## Security Considerations

1. **Firewall Configuration**:
   ```bash
   # Allow only necessary ports
   sudo ufw allow 22    # SSH
   sudo ufw allow 80    # HTTP
   sudo ufw allow 443   # HTTPS
   sudo ufw enable
   ```

2. **Regular Security Updates**:
   ```bash
   # Update system packages
   sudo apt update && sudo apt upgrade -y
   
   # Update Docker images
   docker-compose -f docker-compose.prod.yml pull
   docker-compose -f docker-compose.prod.yml up -d
   ```

3. **Access Control**:
   - Use SSH keys instead of passwords
   - Implement proper user permissions
   - Regular security audits

This deployment guide provides a comprehensive foundation for deploying and maintaining the Acurio application in production.
