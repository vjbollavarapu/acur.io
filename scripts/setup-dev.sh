#!/bin/bash

# Acurio Development Setup Script
# This script sets up the development environment for both backend and frontend

set -e  # Exit on error

echo "🚀 Starting Acurio Development Environment Setup..."
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

# Check if required commands exist
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
print_info "Checking prerequisites..."

if ! command_exists python3; then
    print_error "Python 3 is not installed. Please install Python 3.10 or higher."
    exit 1
fi
print_success "Python 3 found"

if ! command_exists node; then
    print_error "Node.js is not installed. Please install Node.js 18 or higher."
    exit 1
fi
print_success "Node.js found"

if ! command_exists psql; then
    print_error "PostgreSQL is not installed. Please install PostgreSQL 14 or higher."
    exit 1
fi
print_success "PostgreSQL found"

if ! command_exists redis-cli; then
    print_error "Redis is not installed. Please install Redis 6 or higher."
    exit 1
fi
print_success "Redis found"

echo ""
print_info "All prerequisites met!"
echo ""

# Setup Backend
print_info "Setting up Backend..."

cd apps/backend

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    print_info "Creating Python virtual environment..."
    python3 -m venv venv
    print_success "Virtual environment created"
else
    print_success "Virtual environment already exists"
fi

# Activate virtual environment
print_info "Activating virtual environment..."
source venv/bin/activate

# Install backend dependencies
print_info "Installing backend dependencies..."
pip install --upgrade pip > /dev/null
pip install -r requirements.txt > /dev/null
print_success "Backend dependencies installed"

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    print_info "Creating backend .env file..."
    cp .env.example .env
    print_success "Backend .env file created (please update with your settings)"
else
    print_success "Backend .env file already exists"
fi

# Check if database exists
print_info "Checking database..."
if psql -U postgres -lqt | cut -d \| -f 1 | grep -qw acurio_db; then
    print_success "Database 'acurio_db' already exists"
else
    print_info "Creating database 'acurio_db'..."
    createdb -U postgres acurio_db 2>/dev/null || {
        print_error "Failed to create database. You may need to create it manually."
    }
fi

# Run migrations
print_info "Running database migrations..."
python manage.py migrate
print_success "Database migrations completed"

# Create superuser if needed
print_info "Checking for superuser..."
python manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); print('exists' if User.objects.filter(is_superuser=True).exists() else 'not_exists')" | grep -q "exists" && {
    print_success "Superuser already exists"
} || {
    print_info "No superuser found. You'll need to create one manually with: python manage.py createsuperuser"
}

cd ../..

# Setup Frontend
print_info "Setting up Frontend..."

cd apps/frontend

# Install frontend dependencies
print_info "Installing frontend dependencies..."
npm install --silent
print_success "Frontend dependencies installed"

# Create .env.local file if it doesn't exist
if [ ! -f ".env.local" ]; then
    print_info "Creating frontend .env.local file..."
    cp .env.example .env.local
    print_success "Frontend .env.local file created"
else
    print_success "Frontend .env.local file already exists"
fi

cd ../..

echo ""
print_success "🎉 Setup completed successfully!"
echo ""
print_info "To start the development servers:"
echo ""
echo "  Backend:"
echo "    cd apps/backend"
echo "    source venv/bin/activate"
echo "    python manage.py runserver"
echo ""
echo "  Frontend:"
echo "    cd apps/frontend"
echo "    npm run dev"
echo ""
print_info "Or use Docker Compose:"
echo "    docker-compose -f docker-compose.dev.yml up"
echo ""
print_info "Backend will be available at: http://localhost:8000"
print_info "Frontend will be available at: http://localhost:3000"
print_info "API Documentation: http://localhost:8000/api/docs/"
echo ""

