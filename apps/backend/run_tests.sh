#!/bin/bash

# Test runner script for tenant isolation tests

echo "🧪 Running pytest configuration for tenant isolation tests..."

# Install test dependencies
echo "📦 Installing test dependencies..."
pip install -r requirements-test.txt

# Run tenant isolation tests
echo "🏢 Running tenant isolation tests..."
pytest tests/test_tenant_isolation.py -v --tb=short --markers=tenant_isolation

# Run AI integration tests
echo "🤖 Running AI integration tests..."
pytest tests/test_tenant_isolation.py -v --tb=short --markers=ai_integration

# Run all tests with coverage
echo "📊 Running all tests with coverage..."
pytest tests/ -v --cov=. --cov-report=html --cov-report=term-missing

# Run specific test categories
echo "🔍 Running specific test categories..."

# Unit tests
echo "📝 Running unit tests..."
pytest tests/ -v -m unit

# Integration tests
echo "🔗 Running integration tests..."
pytest tests/ -v -m integration

# Slow tests
echo "⏳ Running slow tests..."
pytest tests/ -v -m slow

echo "✅ Test run completed!"
echo "📁 Coverage report available at: htmlcov/index.html"
