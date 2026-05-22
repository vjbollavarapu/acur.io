# Integration Quick Start Guide

This is a quick reference for integrating and running the Acurio backend and frontend.

## 🚀 Quick Start

### Option 1: Docker Compose (Recommended)

```bash
# Start all services
docker-compose -f docker-compose.dev.yml up

# Or in detached mode
docker-compose -f docker-compose.dev.yml up -d

# View logs
docker-compose -f docker-compose.dev.yml logs -f

# Stop services
docker-compose -f docker-compose.dev.yml down
```

### Option 2: Manual Setup

#### One-Time Setup

```bash
# Run the setup script
./scripts/setup-dev.sh
```

#### Starting Services

**Terminal 1 - Backend:**
```bash
cd apps/backend
source venv/bin/activate
python manage.py runserver
```

**Terminal 2 - Celery (Optional):**
```bash
cd apps/backend
source venv/bin/activate
celery -A backend worker -l info
```

**Terminal 3 - Frontend:**
```bash
cd apps/frontend
npm run dev
```

### Option 3: Quick Start Script

```bash
./scripts/start-dev.sh
```

## 🔗 Access Points

- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Documentation:** http://localhost:8000/api/docs/
- **Django Admin:** http://localhost:8000/admin/

## 🧪 Test Integration

```bash
./scripts/test-integration.sh
```

## 📋 Common Commands

### Backend

```bash
# Create superuser
cd apps/backend
python manage.py createsuperuser

# Run migrations
python manage.py migrate

# Create new migration
python manage.py makemigrations

# Shell
python manage.py shell

# Collect static files
python manage.py collectstatic
```

### Frontend

```bash
# Install dependencies
npm install

# Development server
npm run dev

# Build for production
npm run build

# Start production server
npm start

# Run tests
npm test
```

### Docker

```bash
# Build containers
docker-compose -f docker-compose.dev.yml build

# Rebuild specific service
docker-compose -f docker-compose.dev.yml build backend

# View logs for specific service
docker-compose -f docker-compose.dev.yml logs -f backend

# Execute command in running container
docker-compose -f docker-compose.dev.yml exec backend python manage.py migrate

# Stop and remove all containers
docker-compose -f docker-compose.dev.yml down -v
```

## 🐛 Troubleshooting

### Port Already in Use

```bash
# Find process using port 8000
lsof -i :8000

# Kill process
kill -9 <PID>
```

### Database Connection Issues

```bash
# Check if PostgreSQL is running
pg_isready -h localhost -p 5432

# Start PostgreSQL (macOS)
brew services start postgresql@15

# Connect to database
psql -U acurio_user -d acurio_db
```

### Redis Connection Issues

```bash
# Check if Redis is running
redis-cli ping

# Start Redis (macOS)
brew services start redis
```

### Clear Frontend Cache

```bash
cd apps/frontend
rm -rf .next
rm -rf node_modules
npm install
```

### Reset Database

```bash
cd apps/backend
python manage.py flush
python manage.py migrate
python manage.py createsuperuser
```

## 📖 Documentation

- **Full Integration Guide:** [docs/BACKEND_FRONTEND_INTEGRATION_GUIDE.md](docs/BACKEND_FRONTEND_INTEGRATION_GUIDE.md)
- **Application Modules:** [docs/APPLICATION_MODULES_AND_FEATURES.md](docs/APPLICATION_MODULES_AND_FEATURES.md)
- **API Documentation:** [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md)
- **Authentication Guide:** [docs/AUTHENTICATION_GUIDE.md](docs/AUTHENTICATION_GUIDE.md)
- **Multi-Tenant Guide:** [docs/MULTI_TENANT.md](docs/MULTI_TENANT.md)

## 🔐 Default Credentials

After running `python manage.py createsuperuser`, use those credentials to login.

## 💡 Development Tips

1. **Use API Documentation:** Visit http://localhost:8000/api/docs/ to explore all available endpoints
2. **Hot Reload:** Both frontend and backend support hot reload during development
3. **Environment Variables:** Check `.env` (backend) and `.env.local` (frontend) for configuration
4. **Logs:** Monitor terminal output for errors and debugging information
5. **Browser DevTools:** Use Network tab to inspect API calls from frontend

## 🎯 Next Steps

1. Create a superuser account
2. Login to the frontend
3. Explore the API documentation
4. Test the authentication flow
5. Create sample data through the admin panel
6. Test reconciliation features

## 🆘 Support

For detailed troubleshooting, refer to the [Full Integration Guide](docs/BACKEND_FRONTEND_INTEGRATION_GUIDE.md).

