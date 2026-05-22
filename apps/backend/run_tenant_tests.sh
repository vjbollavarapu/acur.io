#!/bin/bash

# Test runner script for tenant isolation, membership validation, and auto-stamping tests

echo "🧪 Running Acurio Backend Tests"
echo "================================"

# Activate virtual environment
source venv/bin/activate

# Run specific test modules
echo "📋 Running Tenant Isolation Tests..."
python -m pytest tests/test_tenant_isolation.py -v --tb=short

echo "📋 Running Membership Validation Tests..."
python -m pytest tests/test_membership_validation.py -v --tb=short

echo "📋 Running Auto-Stamping Tests..."
python -m pytest tests/test_auto_stamping.py -v --tb=short

echo "📋 Running All Tenant Tests..."
python -m pytest tests/ -k "tenant_isolation or membership_validation or auto_stamping" -v --tb=short

echo "✅ All tests completed!"
