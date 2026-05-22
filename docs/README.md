# Acurio Project

A full-stack web application with Django REST Framework backend and Next.js frontend.

## Project Structure

```
acurio/
├── backend/                 # Django REST Framework API
│   ├── acurio_backend/     # Django project settings
│   ├── requirements.txt    # Python dependencies
│   ├── Dockerfile         # Backend container configuration
│   └── venv/              # Python virtual environment
├── frontend/               # Next.js application
│   ├── src/               # Source code
│   ├── package.json       # Node.js dependencies
│   ├── Dockerfile         # Frontend container configuration
│   └── env.example        # Frontend environment variables
├── docker-compose.yml     # Multi-container orchestration
├── env.example           # Environment variables template
└── README.md            # This file
```

## Services

- **PostgreSQL**: Database
- **Redis**: Task queue and caching
- **Django Backend**: REST API server
- **Celery**: Background task processing
- **Next.js Frontend**: React application with TailwindCSS and shadcn/ui

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Node.js 18+ (for local development)
- Python 3.11+ (for local development)

### Setup

1. **Clone and navigate to the project:**
   ```bash
   cd acurio
   ```

2. **Create environment file:**
   ```bash
   cp env.example .env
   ```

3. **Start all services with Docker Compose:**
   ```bash
   docker-compose up --build
   ```

4. **Access the applications:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - Django Admin: http://localhost:8000/admin

### Local Development

#### Backend Development

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Activate virtual environment:**
   ```bash
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations:**
   ```bash
   python manage.py migrate
   ```

5. **Create superuser:**
   ```bash
   python manage.py createsuperuser
   ```

6. **Start development server:**
   ```bash
   python manage.py runserver
   ```

#### Frontend Development

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start development server:**
   ```bash
   npm run dev
   ```

## Environment Variables

Copy `env.example` to `.env` and configure the following variables:

### Django Settings
- `DEBUG`: Enable/disable debug mode
- `SECRET_KEY`: Django secret key (change in production)
- `ALLOWED_HOSTS`: Comma-separated list of allowed hosts

### Database
- `POSTGRES_DB`: Database name
- `POSTGRES_USER`: Database user
- `POSTGRES_PASSWORD`: Database password
- `POSTGRES_HOST`: Database host
- `POSTGRES_PORT`: Database port

### Redis
- `REDIS_URL`: Redis connection URL

### Frontend
- `NEXT_PUBLIC_API_URL`: Backend API URL
- `NEXT_PUBLIC_API_BASE_URL`: Backend base URL

## Docker Commands

```bash
# Start all services
docker-compose up

# Start in background
docker-compose up -d

# Rebuild and start
docker-compose up --build

# Stop all services
docker-compose down

# View logs
docker-compose logs -f

# Execute commands in containers
docker-compose exec backend python manage.py shell
docker-compose exec frontend npm run build
```

## Development Tools

### Backend
- Django REST Framework for API development
- Celery for background tasks
- PostgreSQL for data persistence
- Redis for caching and message broker

### Frontend
- Next.js 14 with App Router
- TypeScript for type safety
- TailwindCSS for styling
- shadcn/ui for UI components
- ESLint for code linting

## API Documentation

Once the backend is running, you can access:
- API Root: http://localhost:8000/api/
- Django Admin: http://localhost:8000/admin/
- API Browsable Interface: http://localhost:8000/api/

## Contributing

1. Create a feature branch
2. Make your changes
3. Test your changes
4. Submit a pull request

## License

This project is licensed under the MIT License.
