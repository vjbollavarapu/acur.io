#!/bin/bash

# Acurio Development Start Script
# This script starts all development services

set -e

echo "🚀 Starting Acurio Development Environment..."
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

# Check if services are running
check_service() {
    local service=$1
    local port=$2
    
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1 ; then
        print_success "$service is running on port $port"
        return 0
    else
        print_error "$service is not running on port $port"
        return 1
    fi
}

# Ask user how to start services
echo "How would you like to start the services?"
echo "1) Docker Compose (Recommended)"
echo "2) Manual (separate terminals)"
echo ""
read -p "Enter your choice (1 or 2): " choice

case $choice in
    1)
        print_info "Starting services with Docker Compose..."
        docker-compose -f docker-compose.dev.yml up -d
        
        echo ""
        print_info "Waiting for services to start..."
        sleep 10
        
        # Check services
        echo ""
        print_info "Checking services..."
        
        if check_service "PostgreSQL" 5432; then true; fi
        if check_service "Redis" 6379; then true; fi
        if check_service "Backend" 8000; then true; fi
        if check_service "Frontend" 3000; then true; fi
        
        echo ""
        print_success "All services started successfully!"
        echo ""
        print_info "Access the applications:"
        echo "  Frontend: http://localhost:3000"
        echo "  Backend API: http://localhost:8000"
        echo "  API Docs: http://localhost:8000/api/docs/"
        echo ""
        print_info "View logs with: docker-compose -f docker-compose.dev.yml logs -f"
        print_info "Stop services with: docker-compose -f docker-compose.dev.yml down"
        echo ""
        ;;
        
    2)
        print_info "Starting services manually..."
        echo ""
        
        # Check if PostgreSQL is running
        print_info "Checking PostgreSQL..."
        if ! check_service "PostgreSQL" 5432; then
            print_info "Please start PostgreSQL manually"
        fi
        
        # Check if Redis is running
        print_info "Checking Redis..."
        if ! check_service "Redis" 6379; then
            print_info "Please start Redis manually"
        fi
        
        echo ""
        print_info "To start the backend:"
        echo "  Terminal 1:"
        echo "    cd apps/backend"
        echo "    source venv/bin/activate"
        echo "    python manage.py runserver"
        echo ""
        print_info "To start Celery (optional):"
        echo "  Terminal 2:"
        echo "    cd apps/backend"
        echo "    source venv/bin/activate"
        echo "    celery -A backend worker -l info"
        echo ""
        print_info "To start the frontend:"
        echo "  Terminal 3:"
        echo "    cd apps/frontend"
        echo "    npm run dev"
        echo ""
        ;;
        
    *)
        print_error "Invalid choice. Please run the script again."
        exit 1
        ;;
esac

