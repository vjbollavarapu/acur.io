# Getting Started with Acurio

This guide will help you set up and run the Acurio platform on your local development environment.

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- **Docker** (version 20.10 or higher)
- **Docker Compose** (version 2.0 or higher)
- **Git** (for cloning the repository)
- **Node.js** (version 18 or higher) - for frontend development
- **Python** (version 3.11 or higher) - for backend development

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd acurio
```

### 2. Environment Setup

Copy the environment template and configure your settings:

```bash
cp env.example .env
```

Edit the `.env` file with your configuration:

```env
# Database Configuration
POSTGRES_DB=acurio_db
POSTGRES_USER=acurio_user
POSTGRES_PASSWORD=your_secure_password
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

# Redis Configuration
REDIS_URL=redis://localhost:6379/0

# Django Configuration
SECRET_KEY=your-django-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Email Configuration (for password reset and MFA)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@acurio.com

# Frontend Configuration
FRONTEND_URL=http://localhost:3000
```

### 3. Start the Application

Start all services using Docker Compose:

```bash
docker-compose up -d
```

This will start:
- PostgreSQL database
- Redis cache
- Django backend
- Celery worker
- Next.js frontend

### 4. Initialize the Database

Run database migrations and create initial data:

```bash
# Enter the backend container
docker-compose exec backend bash

# Run migrations
python manage.py migrate

# Create initial tenant data
python manage.py create_tenant_data

# Create initial authentication data
python manage.py create_auth_data

# Create a superuser (optional)
python manage.py createsuperuser
```

### 5. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/api/docs/
- **Django Admin**: http://localhost:8000/admin/

## 🧪 Test Users

The system creates several test users for different roles:

| Role | Email | Password | Description |
|------|-------|----------|-------------|
| SuperAdmin | superadmin@acurio.com | admin123 | Platform administrator |
| PartnerAdmin | partneradmin@acurio.com | admin123 | Partner-level management |
| FirmAdmin | firmadmin@acurio.com | admin123 | Firm-level operations |
| ClientUser | clientuser@acurio.com | admin123 | Client-specific access |
| MFA User | mfa@acurio.com | admin123 | User with MFA enabled |

## 🔧 Development Setup

### Backend Development

1. **Navigate to backend directory**:
   ```bash
   cd backend
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run development server**:
   ```bash
   python manage.py runserver
   ```

### Frontend Development

1. **Navigate to frontend directory**:
   ```bash
   cd frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Run development server**:
   ```bash
   npm run dev
   ```

## 📡 API Testing

### Using cURL

Test the authentication endpoint:

```bash
# Login
curl -X POST http://localhost:8000/api/users/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "superadmin@acurio.com",
    "password": "admin123"
  }'
```

### Using the API Documentation

1. Visit http://localhost:8000/api/docs/
2. Use the "Authorize" button to authenticate
3. Test endpoints directly from the interface

## 🐳 Docker Commands

### Useful Docker Commands

```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f

# View logs for specific service
docker-compose logs -f backend

# Rebuild and start
docker-compose up --build -d

# Execute commands in containers
docker-compose exec backend bash
docker-compose exec frontend bash
```

### Database Operations

```bash
# Access PostgreSQL
docker-compose exec db psql -U acurio_user -d acurio_db

# Create database backup
docker-compose exec db pg_dump -U acurio_user acurio_db > backup.sql

# Restore database backup
docker-compose exec -T db psql -U acurio_user -d acurio_db < backup.sql
```

## 🔍 Troubleshooting

### Common Issues

#### 1. Port Already in Use
```bash
# Check what's using the port
lsof -i :8000
lsof -i :3000

# Kill the process
kill -9 <PID>
```

#### 2. Database Connection Issues
```bash
# Check if PostgreSQL is running
docker-compose ps

# Restart database
docker-compose restart db

# Check database logs
docker-compose logs db
```

#### 3. Permission Issues
```bash
# Fix file permissions
sudo chown -R $USER:$USER .

# Fix Docker permissions (Linux)
sudo usermod -aG docker $USER
```

#### 4. Frontend Build Issues
```bash
# Clear node modules and reinstall
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Debug Mode

Enable debug logging in Django:

```python
# In backend/acurio_backend/settings.py
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'DEBUG',
        },
        'users': {
            'handlers': ['console'],
            'level': 'DEBUG',
        },
    },
}
```

## 📚 Next Steps

1. **Explore the API**: Visit http://localhost:8000/api/docs/
2. **Read the Documentation**: Check out the other documentation files
3. **Set up MFA**: Test the multi-factor authentication features
4. **Create Tenants**: Use the tenant management APIs
5. **Customize**: Modify the code to fit your specific needs

## 🆘 Getting Help

If you encounter issues:

1. **Check the logs**: `docker-compose logs -f`
2. **Review the documentation**: Read the relevant documentation files
3. **Search issues**: Look for similar issues in the repository
4. **Create an issue**: Submit a detailed bug report

## 🔄 Updates

To update the application:

```bash
# Pull latest changes
git pull origin main

# Rebuild containers
docker-compose up --build -d

# Run migrations
docker-compose exec backend python manage.py migrate
```

---

*This guide should get you up and running with Acurio quickly. For more detailed information, refer to the other documentation files.*
