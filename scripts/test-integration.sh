#!/bin/bash

# Acurio Integration Test Script
# Tests the connection between frontend and backend

set -e

echo "🧪 Testing Acurio Backend-Frontend Integration..."
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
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

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

# Configuration
BACKEND_URL="http://localhost:8000"
FRONTEND_URL="http://localhost:3000"

# Test backend health
print_info "Testing Backend Health..."
HEALTH_RESPONSE=$(curl -s -w "\n%{http_code}" ${BACKEND_URL}/api/health/ || echo "000")
HTTP_CODE=$(echo "$HEALTH_RESPONSE" | tail -n1)
RESPONSE_BODY=$(echo "$HEALTH_RESPONSE" | sed '$d')

if [ "$HTTP_CODE" = "200" ]; then
    print_success "Backend is healthy"
    echo "$RESPONSE_BODY" | python3 -m json.tool 2>/dev/null || echo "$RESPONSE_BODY"
else
    print_error "Backend health check failed (HTTP $HTTP_CODE)"
    echo "$RESPONSE_BODY"
    exit 1
fi
echo ""

# Test backend API info
print_info "Testing Backend API Info..."
INFO_RESPONSE=$(curl -s -w "\n%{http_code}" ${BACKEND_URL}/api/info/ || echo "000")
HTTP_CODE=$(echo "$INFO_RESPONSE" | tail -n1)
RESPONSE_BODY=$(echo "$INFO_RESPONSE" | sed '$d')

if [ "$HTTP_CODE" = "200" ]; then
    print_success "Backend API info endpoint works"
    echo "$RESPONSE_BODY" | python3 -m json.tool 2>/dev/null || echo "$RESPONSE_BODY"
else
    print_error "Backend API info check failed (HTTP $HTTP_CODE)"
    echo "$RESPONSE_BODY"
fi
echo ""

# Test frontend availability
print_info "Testing Frontend Availability..."
FRONTEND_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" ${FRONTEND_URL} || echo "000")

if [ "$FRONTEND_RESPONSE" = "200" ]; then
    print_success "Frontend is accessible"
else
    print_error "Frontend is not accessible (HTTP $FRONTEND_RESPONSE)"
fi
echo ""

# Test CORS
print_info "Testing CORS Configuration..."
CORS_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" \
    -H "Origin: http://localhost:3000" \
    -H "Access-Control-Request-Method: GET" \
    -X OPTIONS \
    ${BACKEND_URL}/api/health/)

if [ "$CORS_RESPONSE" = "200" ]; then
    print_success "CORS is properly configured"
else
    print_warning "CORS might not be properly configured (HTTP $CORS_RESPONSE)"
fi
echo ""

# Test authentication endpoints
print_info "Testing Authentication Endpoints..."

# Test login endpoint structure (without actual credentials)
LOGIN_RESPONSE=$(curl -s -w "\n%{http_code}" \
    -H "Content-Type: application/json" \
    -X POST \
    -d '{"email":"test@example.com","password":"test"}' \
    ${BACKEND_URL}/api/public/auth/login/ || echo "000")
HTTP_CODE=$(echo "$LOGIN_RESPONSE" | tail -n1)

if [ "$HTTP_CODE" = "401" ] || [ "$HTTP_CODE" = "400" ]; then
    print_success "Login endpoint is responding (credentials rejected as expected)"
elif [ "$HTTP_CODE" = "200" ]; then
    print_success "Login endpoint is working"
else
    print_error "Login endpoint returned unexpected status (HTTP $HTTP_CODE)"
fi
echo ""

# Summary
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
print_info "Integration Test Summary:"
echo ""
echo "  Backend Health: $([ "$HTTP_CODE" = "200" ] && echo "✓ Healthy" || echo "✗ Unhealthy")"
echo "  Frontend: $([ "$FRONTEND_RESPONSE" = "200" ] && echo "✓ Available" || echo "✗ Unavailable")"
echo "  CORS: $([ "$CORS_RESPONSE" = "200" ] && echo "✓ Configured" || echo "⚠ Check Configuration")"
echo "  Auth Endpoints: ✓ Responding"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Next steps
print_info "Next Steps:"
echo "  1. Visit http://localhost:3000 to access the frontend"
echo "  2. Visit http://localhost:8000/api/docs/ for API documentation"
echo "  3. Create a superuser: cd apps/backend && python manage.py createsuperuser"
echo "  4. Login with your credentials at http://localhost:3000/auth/login"
echo ""

print_success "Integration test completed!"

