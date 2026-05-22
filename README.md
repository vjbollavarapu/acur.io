# Acurio - AI-Powered Reconciliation & Compliance Platform

Acurio is an enterprise-grade, AI-powered platform for financial reconciliation, tax compliance management, and automated reporting. Built with Django and Next.js, it provides comprehensive multi-tenant architecture for accounting firms and their clients.

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- PostgreSQL 14+
- Redis 6+
- Docker & Docker Compose (optional but recommended)

### Start with Docker Compose (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd acurio

# Start all services
docker-compose -f docker-compose.dev.yml up

# Access the application
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
# API Docs: http://localhost:8000/api/docs/
```

### Manual Setup

```bash
# Run the automated setup script
./scripts/setup-dev.sh

# Start the services
./scripts/start-dev.sh

# Or start manually (see INTEGRATION_QUICKSTART.md)
```

---

## 📖 Documentation

### Quick References
- 📋 **[Quick Start Guide](INTEGRATION_QUICKSTART.md)** - Fast reference for common tasks
- 📊 **[Integration Summary](INTEGRATION_SUMMARY.md)** - Current integration status

### Comprehensive Guides
- 🔗 **[Backend-Frontend Integration](docs/BACKEND_FRONTEND_INTEGRATION_GUIDE.md)** - Complete integration setup
- 📱 **[Application Modules & Features](docs/APPLICATION_MODULES_AND_FEATURES.md)** - Full feature documentation
- 🔐 **[Authentication Guide](docs/AUTHENTICATION_GUIDE.md)** - Auth implementation details
- 🏢 **[Multi-Tenant Architecture](docs/MULTI_TENANT.md)** - Tenant management guide
- 🔌 **[Integrations](docs/INTEGRATIONS_APP.md)** - External system integrations
- 📡 **[API Documentation](docs/API_DOCUMENTATION.md)** - API reference

---

## 🏗️ Project Structure

```
acurio/
├── apps/
│   ├── backend/              # Django backend application
│   │   ├── api/             # Core API endpoints
│   │   ├── users/           # User management & authentication
│   │   ├── tenants/         # Multi-tenant management
│   │   ├── reconciliation/  # AI-powered reconciliation
│   │   ├── compliance/      # Tax compliance & regulatory
│   │   ├── integrations/    # External system integrations
│   │   ├── billing/         # Subscription & billing
│   │   ├── reporting/       # Advanced reporting
│   │   ├── admin_management/# Platform administration
│   │   └── waitlist/        # Waitlist management
│   │
│   └── frontend/            # Next.js frontend application
│       ├── app/             # Next.js app directory
│       ├── components/      # React components
│       ├── lib/             # Utilities & API client
│       └── src/             # Additional source files
│
├── docs/                    # Documentation
├── docker/                  # Docker configurations
├── scripts/                 # Helper scripts
├── nginx/                   # Nginx configuration
├── docker-compose.dev.yml   # Development environment
└── docker-compose.prod.yml  # Production environment
```

---

## ✨ Key Features

### 🤖 AI-Powered Reconciliation
- Intelligent transaction matching with ML
- Fuzzy matching and tolerance-based matching
- Automated anomaly detection
- AI-generated explanations for unmatched transactions
- Configurable matching rules

### 📊 Tax Compliance Management
- Multi-jurisdiction support
- Configurable tax rules engine
- Pre-filing compliance checks
- AI-generated compliance reports
- Risk assessment and scoring
- Filing checklists with risk analysis

### 🏢 Multi-Tenant Architecture
- Hierarchical organization structure (Partner → Firm → Client)
- Tenant isolation and data segregation
- White-labeling support
- Tenant-specific configurations
- Partner commission tracking

### 🔐 Advanced Security
- JWT-based authentication with automatic refresh
- Multi-factor authentication (MFA)
- Role-based access control (RBAC)
- Comprehensive audit logging
- Session management
- Password policies

### 🔌 System Integrations
- QuickBooks, Xero, MYOB
- SAP, Oracle NetSuite
- Banking systems
- Custom integrations
- File-based imports (CSV, Excel, PDF)
- Real-time webhook support
- OAuth2 authentication

### 📈 Advanced Reporting
- Scheduled report generation
- Multiple export formats (PDF, Excel, CSV, JSON)
- AI-powered insights and recommendations
- Tax health scoring
- Compliance scorecards
- Custom report templates

### 💳 Billing & Subscriptions
- Stripe integration
- Multiple subscription tiers
- Usage-based billing
- Commission management for partners
- Usage analytics and tracking

---

## 🛠️ Technology Stack

### Backend
- **Framework:** Django 4.2.7
- **API:** Django REST Framework
- **Database:** PostgreSQL 15
- **Cache/Queue:** Redis 7
- **Task Queue:** Celery
- **Authentication:** JWT (djangorestframework-simplejwt)
- **API Documentation:** drf-spectacular (OpenAPI/Swagger)
- **Payment Processing:** Stripe

### Frontend
- **Framework:** Next.js 14.2.16
- **Language:** TypeScript
- **UI Library:** React 18
- **HTTP Client:** Axios
- **Styling:** Tailwind CSS
- **State Management:** React Context API
- **UI Components:** Radix UI, shadcn/ui

---

## 🔗 Access Points

| Service | URL | Description |
|---------|-----|-------------|
| Frontend | http://localhost:3000 | Main application |
| Backend API | http://localhost:8000 | API server |
| API Documentation | http://localhost:8000/api/docs/ | Swagger UI |
| Django Admin | http://localhost:8000/admin/ | Admin panel |
| Health Check | http://localhost:8000/api/health/ | Service status |

---

## 📋 Available Scripts

### Development

```bash
# Setup development environment
./scripts/setup-dev.sh

# Start all services
./scripts/start-dev.sh

# Test integration
./scripts/test-integration.sh
```

### Backend Commands

```bash
cd apps/backend

# Create superuser
python manage.py createsuperuser

# Run migrations
python manage.py migrate

# Create migrations
python manage.py makemigrations

# Start development server
python manage.py runserver

# Start Celery worker
celery -A backend worker -l info

# Start Celery beat
celery -A backend beat -l info

# Run tests
python manage.py test

# Django shell
python manage.py shell
```

### Frontend Commands

```bash
cd apps/frontend

# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Start production server
npm start

# Run linter
npm run lint

# Run tests
npm test

# Run E2E tests
npm run test:e2e
```

### Docker Commands

```bash
# Start all services
docker-compose -f docker-compose.dev.yml up

# Start in detached mode
docker-compose -f docker-compose.dev.yml up -d

# View logs
docker-compose -f docker-compose.dev.yml logs -f

# Stop services
docker-compose -f docker-compose.dev.yml down

# Rebuild containers
docker-compose -f docker-compose.dev.yml up --build

# Execute command in container
docker-compose -f docker-compose.dev.yml exec backend python manage.py migrate
```

---

## 🧪 Testing

### Backend Tests

```bash
cd apps/backend
python manage.py test
```

### Frontend Tests

```bash
cd apps/frontend

# Unit tests
npm run test:unit

# E2E tests with Cypress
npm run test:e2e

# E2E tests with Playwright
npm run playwright:test
```

### Integration Tests

```bash
# Run integration test script
./scripts/test-integration.sh

# Manual API testing
curl http://localhost:8000/api/health/
```

---

## 🔧 Configuration

### Backend Environment Variables

Create `apps/backend/.env`:

```env
DEBUG=True
SECRET_KEY=your-secret-key
ALLOWED_HOSTS=localhost,127.0.0.1

POSTGRES_DB=acurio_db
POSTGRES_USER=acurio_user
POSTGRES_PASSWORD=your_password
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

REDIS_URL=redis://localhost:6379/0

STRIPE_SECRET_KEY=sk_test_xxx
STRIPE_PUBLISHABLE_KEY=pk_test_xxx

FRONTEND_URL=http://localhost:3000
```

### Frontend Environment Variables

Create `apps/frontend/.env.local`:

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api
NEXT_PUBLIC_API_PUBLIC_URL=http://localhost:8000/api/public
NEXT_PUBLIC_API_TENANT_URL=http://localhost:8000/api/tenant
NEXT_PUBLIC_API_ADMIN_URL=http://localhost:8000/api/admin

NEXT_PUBLIC_APP_NAME=Acurio
NEXT_PUBLIC_APP_VERSION=1.0.0

NODE_ENV=development
```

---

## 📊 API Endpoints

### Public API (No Authentication)
- `POST /api/public/auth/login/` - User login
- `POST /api/public/auth/register/` - User registration
- `POST /api/public/auth/forgot-password/` - Password reset
- `GET /api/health/` - Health check

### Tenant API (JWT Required)
- `GET /api/tenant/dashboard/` - Dashboard data
- `GET /api/tenant/reconciliation/jobs/` - Reconciliation jobs
- `GET /api/tenant/compliance/checks/` - Compliance checks
- `GET /api/tenant/reporting/reports/` - Reports

### Admin API (Admin Role Required)
- `GET /api/admin/subscription-plans/` - Subscription plans
- `GET /api/admin/subscriptions/` - Subscriptions
- `GET /api/admin/usage-analytics/` - Usage analytics
- `GET /api/admin/system-metrics/` - System metrics

**Full API Documentation:** http://localhost:8000/api/docs/

---

## 🚢 Deployment

### Production Environment

Refer to:
- [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for deployment instructions
- [docker-compose.prod.yml](docker-compose.prod.yml) for production configuration

### Environment Checklist

- [ ] Set `DEBUG=False` in backend
- [ ] Use strong `SECRET_KEY`
- [ ] Configure production database
- [ ] Set up Redis in production
- [ ] Configure CORS for production domain
- [ ] Set up Celery workers
- [ ] Configure Stripe production keys
- [ ] Set up email service
- [ ] Enable HTTPS
- [ ] Configure backups
- [ ] Set up monitoring
- [ ] Configure logging

---

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is proprietary software. All rights reserved.

---

## 🆘 Support

### Getting Help

1. **Documentation:** Check the `docs/` directory
2. **API Docs:** Visit http://localhost:8000/api/docs/
3. **Integration Issues:** See [BACKEND_FRONTEND_INTEGRATION_GUIDE.md](docs/BACKEND_FRONTEND_INTEGRATION_GUIDE.md)
4. **Troubleshooting:** See [INTEGRATION_QUICKSTART.md](INTEGRATION_QUICKSTART.md)

### Common Issues

- **Port conflicts:** Kill processes using ports 3000, 8000, 5432, 6379
- **Database connection:** Check PostgreSQL service status
- **Redis connection:** Check Redis service status
- **CORS errors:** Verify CORS settings in backend
- **Token errors:** Clear browser localStorage and login again

---

## 📈 Roadmap

### Current Features (v1.0)
- ✅ AI-powered reconciliation
- ✅ Tax compliance management
- ✅ Multi-tenant architecture
- ✅ Advanced reporting
- ✅ System integrations
- ✅ Billing & subscriptions

### Planned Features (v2.0)
- [ ] Enhanced ML models
- [ ] Real-time collaboration
- [ ] Mobile applications
- [ ] Advanced analytics dashboard
- [ ] Additional integrations
- [ ] White-label customization

---

## 👥 Team

**Acurio Development Team**

- Platform Architecture
- AI/ML Engineering
- Backend Development
- Frontend Development
- DevOps & Infrastructure

---

## 🙏 Acknowledgments

- Django community
- Next.js community
- Open-source contributors
- All our users and partners

---

**Version:** 1.0.0  
**Last Updated:** October 2025  
**Status:** ✅ Production Ready

---

## 🎯 Next Steps

1. **First Time Setup:**
   ```bash
   ./scripts/setup-dev.sh
   ```

2. **Create Superuser:**
   ```bash
   cd apps/backend
   python manage.py createsuperuser
   ```

3. **Start Development:**
   ```bash
   ./scripts/start-dev.sh
   ```

4. **Access Application:**
   - Frontend: http://localhost:3000
   - Backend: http://localhost:8000
   - API Docs: http://localhost:8000/api/docs/

5. **Read Documentation:**
   - Start with [INTEGRATION_QUICKSTART.md](INTEGRATION_QUICKSTART.md)
   - Then [BACKEND_FRONTEND_INTEGRATION_GUIDE.md](docs/BACKEND_FRONTEND_INTEGRATION_GUIDE.md)

---

## 🔧 Operations

### Email Setup

Configure email settings in your environment variables:

```bash
# Email Configuration
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
DEFAULT_FROM_EMAIL=noreply@yourcompany.com
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password

# Company Information
COMPANY_NAME="Your Company Name"
COMPANY_ADDRESS="Your Company Address"
BANK_DETAILS="Your Bank Details"
PAYMENT_URL="https://your-payment-url.com"
FRONTEND_URL="http://localhost:3000"
```

### Scheduled Tasks

#### Weekly Advisory Refresh
- **Schedule**: Every Monday at 08:00 UTC
- **Task**: `advisory_refresh_weekly`
- **Purpose**: Generates fresh AI insights for all tenants
- **Configuration**: Set in `backend/celery.py`

#### Monthly Model Retraining
- **Schedule**: First day of each month at 02:00 UTC
- **Task**: `monthly_model_retrain`
- **Purpose**: Retrains AI models based on user feedback
- **Configuration**: Set in `backend/celery.py`

#### Credit Check Automation
- **Schedule**: Every Monday at 09:00 UTC (after advisory refresh)
- **Task**: `advisory_credit_check`
- **Purpose**: Automatically checks for overdue invoices and sends reminders
- **Configuration**: Set in `backend/celery.py`

### Feature Flags

Control feature availability via environment variables:

```bash
# Feature Flags (all default to True)
ACURIO_FEATURES_NOTIFICATIONS=true
ACURIO_FEATURES_EXPORTS=true
ACURIO_FEATURES_LEARNING_LOOP=true
```

### Data Retention Policy

#### Learning Data (`learning.jsonl`)
- **Location**: `apps/ai_engine/data/learning.jsonl`
- **Purpose**: Stores user feedback for AI model improvement
- **Retention**: Indefinite (for model training)
- **Backup**: Include in regular database backups
- **Privacy**: Contains anonymized feedback data only

#### Learning Statistics (`learning_stats.json`)
- **Location**: `apps/ai_engine/data/learning_stats.json`
- **Purpose**: Aggregated feedback statistics per tenant
- **Retention**: Indefinite (for analytics)
- **Backup**: Include in regular database backups

#### Model Parameters (`params.json`)
- **Location**: `apps/ai_engine/data/params.json`
- **Purpose**: AI model configuration and thresholds
- **Retention**: Indefinite (for model consistency)
- **Backup**: Critical - include in all backups

### Monitoring & Health Checks

#### Backend Health
- **Endpoint**: `GET /api/health/`
- **Checks**: Database connectivity, Celery workers, AI Engine connection

#### AI Engine Health
- **Endpoint**: `GET http://localhost:8001/health`
- **Checks**: Service status, model loading, data directory access

#### Celery Workers
```bash
# Check worker status
cd apps/backend
celery -A backend inspect active

# Check scheduled tasks
celery -A backend inspect scheduled
```

### Testing

#### Unit Tests
```bash
# Run all tests
make test

# Run specific test modules
cd apps/backend
python manage.py test tests.test_notifications
python manage.py test tests.test_exports
python manage.py test tests.test_feedback
```

#### Smoke Test
```bash
# Run comprehensive smoke test
make smoke-test

# Prerequisites: Both backend and AI engine must be running
make run-backend    # Terminal 1
make run-ai-engine  # Terminal 2
make smoke-test     # Terminal 3
```

### Troubleshooting

#### Common Issues

1. **AI Engine Connection Failed**
   - Check if AI Engine is running on port 8001
   - Verify network connectivity
   - Check AI Engine logs

2. **Celery Tasks Not Running**
   - Verify Redis is running
   - Check Celery worker status
   - Review task logs

3. **Email Not Sending**
   - Verify email configuration
   - Check SMTP credentials
   - Review email backend logs

4. **Feature Not Available**
   - Check feature flags in environment
   - Verify feature flag configuration
   - Review application logs

#### Log Locations
- **Django**: `apps/backend/logs/`
- **Celery**: Check system logs or `celery -A backend events`
- **AI Engine**: Console output or redirect to file

**Happy Coding! 🚀**

