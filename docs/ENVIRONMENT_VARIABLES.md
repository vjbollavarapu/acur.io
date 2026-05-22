# Environment Variables Reference

## 📋 Overview

This document provides a comprehensive reference for all environment variables used in the Acurio platform. Environment variables are used to configure the application for different environments (development, staging, production).

## 📁 File Locations

- **Root**: `.env` (main environment file)
- **Backend**: `backend/.env` (backend-specific variables)
- **Frontend**: `frontend/.env.local` (frontend-specific variables)
- **Template**: `env.example` (template with all variables)

## 🔧 Backend Environment Variables

### Database Configuration

```env
# PostgreSQL Database
POSTGRES_DB=acurio_db
POSTGRES_USER=acurio_user
POSTGRES_PASSWORD=your_secure_password_here
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
DATABASE_URL=postgresql://acurio_user:password@localhost:5432/acurio_db
```

### Redis Configuration

```env
# Redis Cache and Task Queue
REDIS_URL=redis://localhost:6379/0
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0
```

### Django Configuration

```env
# Django Core Settings
SECRET_KEY=your-django-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0
DJANGO_SETTINGS_MODULE=acurio_backend.settings

# Security Settings
SECURE_SSL_REDIRECT=False
SECURE_HSTS_SECONDS=0
SECURE_HSTS_INCLUDE_SUBDOMAINS=False
SECURE_HSTS_PRELOAD=False
SECURE_CONTENT_TYPE_NOSNIFF=True
SECURE_BROWSER_XSS_FILTER=True
X_FRAME_OPTIONS=DENY
```

### Email Configuration

```env
# SMTP Email Settings
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_USE_SSL=False
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@acurio.com
EMAIL_TIMEOUT=30

# Email Templates
EMAIL_TEMPLATE_DIR=backend/templates/emails/
```

### JWT Configuration

```env
# JWT Token Settings
JWT_ACCESS_TOKEN_LIFETIME=3600  # 1 hour in seconds
JWT_REFRESH_TOKEN_LIFETIME=604800  # 7 days in seconds
JWT_ALGORITHM=HS256
JWT_SIGNING_KEY=your-jwt-signing-key
```

### Multi-Tenant Configuration

```env
# Tenant Settings
DEFAULT_TENANT_TYPE=client
MAX_TENANT_HIERARCHY_DEPTH=3
TENANT_ISOLATION_ENABLED=True
TENANT_SUBDOMAIN_ENABLED=True
TENANT_HEADER_ENABLED=True
```

### File Storage Configuration

```env
# Media Files
MEDIA_ROOT=backend/media/
MEDIA_URL=/media/
STATIC_ROOT=backend/staticfiles/
STATIC_URL=/static/

# File Upload Limits
MAX_UPLOAD_SIZE=10485760  # 10MB in bytes
ALLOWED_FILE_TYPES=pdf,doc,docx,xls,xlsx,csv,txt
```

### Logging Configuration

```env
# Logging Settings
LOG_LEVEL=INFO
LOG_FILE=backend/logs/django.log
LOG_MAX_SIZE=10485760  # 10MB
LOG_BACKUP_COUNT=5
LOG_FORMAT=%(asctime)s - %(name)s - %(levelname)s - %(message)s
```

### Celery Configuration

```env
# Celery Task Queue
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
CELERY_ACCEPT_CONTENT=json
CELERY_TASK_SERIALIZER=json
CELERY_RESULT_SERIALIZER=json
CELERY_TIMEZONE=UTC
CELERY_ENABLE_UTC=True
```

### API Configuration

```env
# API Settings
API_VERSION=v1
API_PAGE_SIZE=20
API_MAX_PAGE_SIZE=100
API_DEFAULT_ORDERING=-created_at
API_RATE_LIMIT=100  # requests per minute
```

### Security Configuration

```env
# Security Settings
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
CORS_ALLOW_CREDENTIALS=True
CORS_ALLOW_ALL_ORIGINS=False
CORS_ALLOWED_HEADERS=*
CORS_ALLOWED_METHODS=GET,POST,PUT,PATCH,DELETE,OPTIONS

# Session Settings
SESSION_COOKIE_AGE=3600  # 1 hour
SESSION_COOKIE_SECURE=False
SESSION_COOKIE_HTTPONLY=True
SESSION_COOKIE_SAMESITE=Lax
```

## 🌐 Frontend Environment Variables

### API Configuration

```env
# Backend API
NEXT_PUBLIC_API_URL=http://localhost:8000/api
NEXT_PUBLIC_API_VERSION=v1
NEXT_PUBLIC_WS_URL=ws://localhost:8000/ws
```

### Application Configuration

```env
# App Settings
NEXT_PUBLIC_APP_NAME=Acurio
NEXT_PUBLIC_APP_VERSION=1.0.0
NEXT_PUBLIC_APP_DESCRIPTION=AI-powered reconciliation and compliance platform
NEXT_PUBLIC_APP_URL=http://localhost:3000
```

### Authentication Configuration

```env
# Auth Settings
NEXT_PUBLIC_JWT_STORAGE_KEY=acurio_token
NEXT_PUBLIC_REFRESH_TOKEN_KEY=acurio_refresh_token
NEXT_PUBLIC_AUTH_REDIRECT_URL=/dashboard
NEXT_PUBLIC_LOGIN_URL=/login
```

### Feature Flags

```env
# Feature Toggles
NEXT_PUBLIC_ENABLE_MFA=true
NEXT_PUBLIC_ENABLE_TENANT_SWITCHING=true
NEXT_PUBLIC_ENABLE_AUDIT_LOGS=true
NEXT_PUBLIC_ENABLE_DARK_MODE=true
NEXT_PUBLIC_ENABLE_NOTIFICATIONS=true
```

### Third-Party Services

```env
# External Services
NEXT_PUBLIC_GOOGLE_ANALYTICS_ID=GA_MEASUREMENT_ID
NEXT_PUBLIC_SENTRY_DSN=https://your-sentry-dsn
NEXT_PUBLIC_MIXPANEL_TOKEN=your-mixpanel-token
```

## 🐳 Docker Configuration

### Docker Compose Variables

```env
# Docker Compose
COMPOSE_PROJECT_NAME=acurio
COMPOSE_FILE=docker-compose.yml
COMPOSE_PROFILES=development

# Container Names
POSTGRES_CONTAINER=acurio_db
REDIS_CONTAINER=acurio_redis
BACKEND_CONTAINER=acurio_backend
FRONTEND_CONTAINER=acurio_frontend
CELERY_CONTAINER=acurio_celery
```

### Container Configuration

```env
# Container Settings
BACKEND_PORT=8000
FRONTEND_PORT=3000
POSTGRES_PORT=5432
REDIS_PORT=6379

# Volume Mounts
BACKEND_VOLUME=./backend:/app
FRONTEND_VOLUME=./frontend:/app
POSTGRES_VOLUME=postgres_data:/var/lib/postgresql/data
REDIS_VOLUME=redis_data:/data
```

## 🔒 Production Environment Variables

### Security (Production)

```env
# Production Security
DEBUG=False
SECRET_KEY=your-production-secret-key
ALLOWED_HOSTS=api.acurio.com,www.acurio.com
SECURE_SSL_REDIRECT=True
SECURE_HSTS_SECONDS=31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS=True
SECURE_HSTS_PRELOAD=True
SECURE_PROXY_SSL_HEADER=HTTP_X_FORWARDED_PROTO,https
```

### Database (Production)

```env
# Production Database
DATABASE_URL=postgresql://user:password@prod-db-host:5432/acurio_prod
POSTGRES_DB=acurio_prod
POSTGRES_USER=acurio_prod_user
POSTGRES_PASSWORD=strong_production_password
POSTGRES_HOST=prod-db-host
POSTGRES_PORT=5432
```

### Redis (Production)

```env
# Production Redis
REDIS_URL=redis://prod-redis-host:6379/0
REDIS_HOST=prod-redis-host
REDIS_PORT=6379
REDIS_PASSWORD=redis_production_password
```

### Email (Production)

```env
# Production Email
EMAIL_HOST=smtp.sendgrid.net
EMAIL_PORT=587
EMAIL_HOST_USER=apikey
EMAIL_HOST_PASSWORD=your-sendgrid-api-key
DEFAULT_FROM_EMAIL=noreply@acurio.com
```

### CDN and Storage (Production)

```env
# Production Storage
AWS_ACCESS_KEY_ID=your-aws-access-key
AWS_SECRET_ACCESS_KEY=your-aws-secret-key
AWS_STORAGE_BUCKET_NAME=acurio-media
AWS_S3_REGION_NAME=us-east-1
AWS_S3_CUSTOM_DOMAIN=cdn.acurio.com
```

## 🧪 Testing Environment Variables

### Test Database

```env
# Test Database
TEST_DATABASE_URL=postgresql://test_user:test_password@localhost:5432/acurio_test
TEST_POSTGRES_DB=acurio_test
TEST_POSTGRES_USER=test_user
TEST_POSTGRES_PASSWORD=test_password
```

### Test Configuration

```env
# Test Settings
TESTING=True
TEST_RUNNER=django.test.runner.DiscoverRunner
TEST_DISCOVERY_ROOT=backend/
TEST_PATTERN=test_*.py
```

## 📊 Monitoring and Analytics

### Application Monitoring

```env
# Monitoring
SENTRY_DSN=https://your-sentry-dsn
SENTRY_ENVIRONMENT=production
SENTRY_RELEASE=1.0.0
SENTRY_SAMPLE_RATE=0.1
```

### Performance Monitoring

```env
# Performance
NEW_RELIC_LICENSE_KEY=your-newrelic-license-key
NEW_RELIC_APP_NAME=Acurio
NEW_RELIC_ENVIRONMENT=production
```

### Analytics

```env
# Analytics
GOOGLE_ANALYTICS_ID=GA_MEASUREMENT_ID
MIXPANEL_TOKEN=your-mixpanel-token
AMPLITUDE_API_KEY=your-amplitude-api-key
```

## 🔧 Development Tools

### Debug Configuration

```env
# Debug Tools
DEBUG_TOOLBAR=True
DEBUG_TOOLBAR_CONFIG=SHOW_TOOLBAR_CALLBACK
DEBUG_SQL=True
DEBUG_QUERIES=True
```

### Code Quality

```env
# Code Quality
BLACK_LINE_LENGTH=88
ISORT_PROFILE=black
FLAKE8_MAX_LINE_LENGTH=88
MYPY_STRICT=True
```

## 📝 Environment File Templates

### Complete .env Template

```env
# =============================================================================
# ACURIO ENVIRONMENT CONFIGURATION
# =============================================================================

# Database Configuration
POSTGRES_DB=acurio_db
POSTGRES_USER=acurio_user
POSTGRES_PASSWORD=your_secure_password_here
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
DATABASE_URL=postgresql://acurio_user:password@localhost:5432/acurio_db

# Redis Configuration
REDIS_URL=redis://localhost:6379/0
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0

# Django Configuration
SECRET_KEY=your-django-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0

# Email Configuration
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@acurio.com

# Frontend Configuration
FRONTEND_URL=http://localhost:3000

# JWT Configuration
JWT_ACCESS_TOKEN_LIFETIME=3600
JWT_REFRESH_TOKEN_LIFETIME=604800

# Multi-Tenant Configuration
DEFAULT_TENANT_TYPE=client
MAX_TENANT_HIERARCHY_DEPTH=3
TENANT_ISOLATION_ENABLED=True

# Security Configuration
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
CORS_ALLOW_CREDENTIALS=True

# Celery Configuration
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# API Configuration
API_VERSION=v1
API_PAGE_SIZE=20
API_MAX_PAGE_SIZE=100
API_RATE_LIMIT=100

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=backend/logs/django.log

# File Storage
MEDIA_ROOT=backend/media/
MEDIA_URL=/media/
STATIC_ROOT=backend/staticfiles/
STATIC_URL=/static/
MAX_UPLOAD_SIZE=10485760
```

## 🚀 Deployment Checklist

### Pre-Deployment

- [ ] Set `DEBUG=False`
- [ ] Generate strong `SECRET_KEY`
- [ ] Configure production database
- [ ] Set up production email service
- [ ] Configure SSL certificates
- [ ] Set up monitoring and logging
- [ ] Configure CDN and file storage
- [ ] Set up backup procedures

### Post-Deployment

- [ ] Test all endpoints
- [ ] Verify email functionality
- [ ] Check monitoring dashboards
- [ ] Test backup procedures
- [ ] Verify SSL configuration
- [ ] Check performance metrics
- [ ] Test error handling
- [ ] Verify security headers

## 🔍 Environment Validation

### Validation Script

```python
# backend/scripts/validate_env.py
import os
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = 'Validate environment variables'
    
    def handle(self, *args, **options):
        required_vars = [
            'SECRET_KEY',
            'DATABASE_URL',
            'REDIS_URL',
            'EMAIL_HOST',
            'EMAIL_HOST_USER',
            'EMAIL_HOST_PASSWORD',
        ]
        
        missing_vars = []
        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            self.stdout.write(
                self.style.ERROR(f'Missing required environment variables: {missing_vars}')
            )
        else:
            self.stdout.write(
                self.style.SUCCESS('All required environment variables are set')
            )
```

---

*This document provides a comprehensive reference for all environment variables used in the Acurio platform.*
