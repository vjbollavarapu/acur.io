#!/bin/bash

# AI Services Startup Script
# Starts Django backend, AI Engine, and Celery worker

echo "Starting Acurio AI Services..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing Django dependencies..."
pip install -r requirements.txt

# Install AI Engine dependencies
echo "Installing AI Engine dependencies..."
cd ../ai_engine
pip install -r requirements.txt
cd ../prjdjango

# Start Redis (if not running)
echo "Starting Redis..."
redis-server --daemonize yes

# Start AI Engine
echo "Starting AI Engine..."
cd ../ai_engine
python run.py dev &
AI_ENGINE_PID=$!
cd ../prjdjango

# Wait for AI Engine to start
echo "Waiting for AI Engine to start..."
sleep 10

# Run Django migrations
echo "Running Django migrations..."
python manage.py makemigrations
python manage.py migrate

# Start Celery worker
echo "Starting Celery worker..."
celery -A prjdjango worker -l info &
CELERY_PID=$!

# Start Django development server
echo "Starting Django development server..."
python manage.py runserver 0.0.0.0:8000 &
DJANGO_PID=$!

echo "All services started!"
echo "Django: http://localhost:8000"
echo "AI Engine: http://localhost:8001"
echo "Celery Worker: Running in background"
echo ""
echo "Press Ctrl+C to stop all services"

# Function to cleanup on exit
cleanup() {
    echo "Stopping services..."
    kill $AI_ENGINE_PID 2>/dev/null
    kill $CELERY_PID 2>/dev/null
    kill $DJANGO_PID 2>/dev/null
    redis-cli shutdown 2>/dev/null
    echo "All services stopped"
}

# Set trap to cleanup on exit
trap cleanup EXIT

# Wait for user to stop
wait
