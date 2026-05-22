# Acurio Makefile
# Provides convenient targets for development and testing

.PHONY: help install test smoke-test clean migrate run-backend run-ai-engine run-frontend

# Default target
help:
	@echo "Acurio Development Commands"
	@echo "=========================="
	@echo ""
	@echo "Setup:"
	@echo "  install          Install all dependencies"
	@echo "  migrate          Run database migrations"
	@echo ""
	@echo "Development:"
	@echo "  run-backend      Start Django backend server"
	@echo "  run-ai-engine    Start AI Engine server"
	@echo "  run-frontend     Start Next.js frontend"
	@echo ""
	@echo "Testing:"
	@echo "  test             Run all unit tests"
	@echo "  smoke-test       Run smoke test (requires both servers running)"
	@echo "  e2e-test         Run end-to-end API test (requires both servers running)"
	@echo "  frontend-test    Run frontend user journey test (requires all services running)"
	@echo "  frontend-test-ui Open frontend test runner in browser"
	@echo ""
	@echo "Utilities:"
	@echo "  clean            Clean up temporary files"
	@echo ""

# Install dependencies
install:
	@echo "Installing backend dependencies..."
	cd apps/backend && source venv/bin/activate && pip install -r requirements.txt
	@echo "Installing AI engine dependencies..."
	cd apps/ai_engine && pip install -r requirements.txt
	@echo "Installing frontend dependencies..."
	cd apps/frontend && npm install

# Run database migrations
migrate:
	@echo "Running database migrations..."
	cd apps/backend && source venv/bin/activate && python manage.py migrate

# Start Django backend server
run-backend:
	@echo "Starting Django backend server..."
	cd apps/backend && source venv/bin/activate && python manage.py runserver

# Start AI Engine server
run-ai-engine:
	@echo "Starting AI Engine server..."
	cd apps/ai_engine && python main.py

# Start Next.js frontend
run-frontend:
	@echo "Starting Next.js frontend..."
	cd apps/frontend && npm run dev

# Run unit tests
test:
	@echo "Running unit tests..."
	cd apps/backend && source venv/bin/activate && python manage.py test tests/ -v 2

# Run smoke test
smoke-test:
	@echo "Running smoke test..."
	@echo "Note: This requires both Django backend and AI Engine to be running"
	cd apps/backend && source venv/bin/activate && python smoke_test.py

# Run end-to-end API test
e2e-test:
	@echo "Running end-to-end API test..."
	@echo "Note: This requires both Django backend and AI Engine to be running"
	cd apps/backend && source venv/bin/activate && python e2e_test.py

# Run frontend user journey test
frontend-test:
	@echo "Running frontend user journey test..."
	@echo "Note: This requires all three services to be running"
	@echo "Installing test dependencies..."
	cd apps/frontend && npm install --package-lock=false < test-package.json
	@echo "Running user journey test..."
	cd apps/frontend && node user_journey_cli.js

# Run frontend user journey test with verbose output
frontend-test-verbose:
	@echo "Running frontend user journey test (verbose)..."
	@echo "Note: This requires all three services to be running"
	cd apps/frontend && node user_journey_cli.js --verbose

# Open frontend test runner in browser
frontend-test-ui:
	@echo "Opening frontend test runner in browser..."
	@echo "Note: This requires all three services to be running"
	@echo "Opening http://localhost:3000/test_runner.html"
	open http://localhost:3000/test_runner.html || xdg-open http://localhost:3000/test_runner.html || echo "Please open http://localhost:3000/test_runner.html in your browser"

# Clean up temporary files
clean:
	@echo "Cleaning up temporary files..."
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name ".pytest_cache" -delete
	rm -rf apps/backend/.coverage
	rm -rf apps/backend/htmlcov
	rm -rf apps/frontend/.next
	rm -rf apps/frontend/node_modules/.cache

# Development setup (install + migrate)
setup: install migrate
	@echo "Development setup complete!"
	@echo "Next steps:"
	@echo "  1. Start backend: make run-backend"
	@echo "  2. Start AI engine: make run-ai-engine"
	@echo "  3. Start frontend: make run-frontend"
	@echo "  4. Run tests: make test"
	@echo "  5. Run smoke test: make smoke-test"
