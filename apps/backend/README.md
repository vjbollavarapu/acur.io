# Backend

Multi-tenant Django REST Framework backend for the Acurio platform with Row-Based Multi-Tenancy (RLS), AI integration, and comprehensive financial management capabilities.

## Overview

This Django project provides a complete backend solution for financial management with:

- **Multi-Tenant Architecture**: Row-Based Multi-Tenancy with automatic tenant isolation
- **AI Integration**: FastAPI AI Engine integration for automated financial analysis
- **Financial Management**: Transaction reconciliation, tax compliance, and advisory services
- **Comprehensive APIs**: RESTful APIs with JWT authentication and tenant filtering
- **Testing Suite**: Complete pytest configuration with tenant isolation tests

## Project Structure

```
backend/
├── backend/          # Django project settings
│   ├── __init__.py
│   ├── settings.py         # Django settings
│   ├── urls.py            # Main URL configuration
│   ├── wsgi.py            # WSGI configuration
│   └── asgi.py            # ASGI configuration
├── accounts/               # User and tenant management
├── core/                   # Core utilities and base models
├── reconciliation/        # Transaction reconciliation
├── compliance/             # Tax compliance and rules
├── advisory/              # AI-driven financial insights
├── audit_trail/           # Audit logging
├── tests/                 # Comprehensive test suite
├── requirements.txt       # Python dependencies
├── requirements-test.txt  # Test dependencies
├── pytest.ini           # Pytest configuration
├── run_tests.sh          # Test runner script
└── manage.py             # Django management script
```

## Features

### Multi-Tenant Architecture
- **Row-Based Multi-Tenancy**: Automatic tenant isolation at the database level
- **Tenant Middleware**: Automatic tenant context resolution
- **Data Isolation**: Complete data separation between tenants
- **Tenant Filtering**: Automatic filtering in all queries

### AI Integration
- **FastAPI AI Engine**: Integration with AI microservice
- **Automated Analysis**: AI-powered transaction reconciliation
- **Tax Classification**: AI-driven tax categorization
- **Financial Forecasting**: AI-powered financial predictions
- **Anomaly Detection**: AI-based fraud detection

### Financial Management
- **Transaction Reconciliation**: Automated transaction matching
- **Tax Compliance**: Tax rule management and filing
- **Advisory Services**: AI-driven financial insights
- **Audit Trail**: Comprehensive audit logging

### API Features
- **RESTful APIs**: Complete REST API with DRF
- **JWT Authentication**: Secure token-based authentication
- **API Versioning**: Versioned API endpoints
- **Comprehensive Documentation**: Swagger/OpenAPI documentation
- **CORS Support**: Cross-origin resource sharing

## Installation

### Prerequisites
- Python 3.11+
- PostgreSQL 13+
- Redis 6+
- Node.js 18+ (for frontend)

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd acurio/apps/acurio_backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment configuration**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

5. **Database setup**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

6. **Run development server**
   ```bash
   python manage.py runserver
   ```

## Configuration

### Environment Variables

```bash
# Database
DB_NAME=acurio_backend
DB_USER=postgres
DB_PASSWORD=password
DB_HOST=localhost
DB_PORT=5432

# Redis
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# AI Engine
AI_ENGINE_URL=http://localhost:8001
AI_ENGINE_TIMEOUT=30
AI_ENGINE_RETRY_ATTEMPTS=3

# Security
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

### Database Configuration

The project uses PostgreSQL with Row-Level Security (RLS) for multi-tenancy:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'acurio_backend',
        'USER': 'postgres',
        'PASSWORD': 'password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## API Endpoints

### Authentication
- `POST /api/v1/auth/login/` - User login
- `POST /api/v1/auth/refresh/` - Token refresh
- `POST /api/v1/auth/logout/` - User logout

### Accounts
- `GET /api/v1/accounts/tenants/` - List tenants
- `POST /api/v1/accounts/tenants/` - Create tenant
- `GET /api/v1/accounts/memberships/` - List memberships

### Reconciliation
- `GET /api/v1/reconciliation/transactions/` - List transactions
- `POST /api/v1/reconciliation/transactions/` - Create transaction
- `POST /api/v1/reconciliation/transactions/run-ai-reconciliation/` - AI reconciliation

### Compliance
- `GET /api/v1/compliance/tax/rules/` - List tax rules
- `POST /api/v1/compliance/tax/rules/` - Create tax rule
- `GET /api/v1/compliance/tax/filings/` - List tax filings
- `POST /api/v1/compliance/tax/filings/` - Create tax filing

### Advisory
- `GET /api/v1/advisory/insights/` - List insights
- `POST /api/v1/advisory/insights/` - Create insight
- `GET /api/v1/advisory/suggestions/suggestions/` - AI suggestions

## Testing

### Run Tests

```bash
# Install test dependencies
pip install -r requirements-test.txt

# Run all tests
pytest tests/ -v --cov=. --cov-report=html

# Run specific test categories
pytest tests/ -v -m tenant_isolation
pytest tests/ -v -m ai_integration

# Use test runner script
./run_tests.sh
```

### Test Categories

- **Tenant Isolation Tests**: Verify data isolation between tenants
- **Membership Validation Tests**: Test user-tenant relationships
- **Auto Tenant Stamping Tests**: Verify automatic tenant_id assignment
- **AI Integration Mock Tests**: Test AI Engine integration with mocked services

## Development

### Code Structure

- **Models**: Django models with tenant isolation
- **Views**: DRF ViewSets with automatic tenant filtering
- **Serializers**: Data serialization with validation
- **URLs**: URL routing with API versioning
- **Middleware**: Tenant context and permission middleware
- **Tasks**: Celery tasks for background processing

### Best Practices

1. **Tenant Isolation**: Always use tenant filtering in queries
2. **AI Integration**: Use async tasks for AI processing
3. **Error Handling**: Implement proper error handling and logging
4. **Testing**: Write comprehensive tests for all functionality
5. **Documentation**: Keep API documentation up to date

## Deployment

### Production Setup

1. **Environment Configuration**
   ```bash
   export DEBUG=False
   export SECRET_KEY=your-production-secret-key
   export DB_NAME=acurio_backend_prod
   ```

2. **Database Migration**
   ```bash
   python manage.py migrate
   python manage.py collectstatic
   ```

3. **Celery Setup**
   ```bash
   celery -A acurio_backend worker -l info
   celery -A acurio_backend beat -l info
   ```

4. **Web Server**
   ```bash
   gunicorn acurio_backend.wsgi:application
   ```

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["gunicorn", "acurio_backend.wsgi:application"]
```

## Monitoring

### Logging
- **Django Logs**: Application logs in `logs/django.log`
- **Celery Logs**: Task execution logs
- **AI Engine Logs**: AI processing logs

### Health Checks
- **Database**: `GET /api/v1/health/database/`
- **Redis**: `GET /api/v1/health/redis/`
- **AI Engine**: `GET /api/v1/health/ai-engine/`

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Write tests for new functionality
5. Run the test suite
6. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue in the repository
- Contact the development team
- Check the documentation

## Changelog

### Version 1.0.0
- Initial release
- Multi-tenant architecture
- AI integration
- Financial management features
- Comprehensive test suite