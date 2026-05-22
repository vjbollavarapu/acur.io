#!/bin/bash

# Acurio End-to-End Test Runner
# This script runs the comprehensive end-to-end API test

set -e  # Exit on any error

echo "🚀 Acurio End-to-End Test Runner"
echo "================================="
echo ""

# Check if we're in the right directory
if [ ! -f "apps/backend/e2e_test.py" ]; then
    echo "❌ Error: Please run this script from the acurio root directory"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "apps/backend/venv" ]; then
    echo "❌ Error: Virtual environment not found. Please run 'make install' first"
    exit 1
fi

# Check if servers are running
echo "🔍 Checking if servers are running..."

# Check Django backend
if ! curl -s http://localhost:8000/api/health/ > /dev/null 2>&1; then
    echo "❌ Error: Django backend is not running on port 8000"
    echo "   Please start it with: make run-backend"
    exit 1
fi

# Check AI Engine
if ! curl -s http://localhost:8001/health > /dev/null 2>&1; then
    echo "❌ Error: AI Engine is not running on port 8001"
    echo "   Please start it with: make run-ai-engine"
    exit 1
fi

echo "✅ Both servers are running"
echo ""

# Run the e2e test
echo "🧪 Running end-to-end test..."
echo ""

cd apps/backend
source venv/bin/activate
python e2e_test.py

# Capture exit code
EXIT_CODE=$?

echo ""
if [ $EXIT_CODE -eq 0 ]; then
    echo "🎉 End-to-end test completed successfully!"
else
    echo "💥 End-to-end test failed!"
fi

exit $EXIT_CODE
