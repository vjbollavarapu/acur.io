# 🧪 Frontend-Backend Integration Test Guide

## 🎯 **Test Objectives**
Verify that all 200+ API endpoints are accessible and the frontend can successfully integrate with the backend.

---

## 🔧 **Prerequisites**

### **1. Services Running**
```bash
# Backend (Django)
curl http://localhost:8000/api/docs/
# Expected: Swagger UI loads

# AI Engine (FastAPI)
curl http://localhost:8001/health
# Expected: {"status": "healthy", "timestamp": "..."}

# Frontend (Next.js)
curl http://localhost:3000
# Expected: Frontend loads
```

### **2. Environment Setup**
```bash
# Backend .env
DEBUG=True
POSTGRES_DB=acurio_db
POSTGRES_USER=acurio_user
POSTGRES_PASSWORD=acurio_password
AI_ENGINE_URL=http://localhost:8001

# Frontend .env.local
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api/v1
NEXT_PUBLIC_API_PUBLIC_URL=http://localhost:8000/api/v1
NEXT_PUBLIC_API_TENANT_URL=http://localhost:8000/api/v1
```

---

## 🔐 **Authentication Flow Test**

### **1. Login Test**
```bash
# Test login endpoint
curl -X POST http://localhost:8000/api/v1/accounts/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "password123"}'

# Expected Response:
# {
#   "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
#   "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
# }
```

### **2. Token Refresh Test**
```bash
# Test token refresh
curl -X POST http://localhost:8000/api/v1/accounts/auth/refresh/ \
  -H "Content-Type: application/json" \
  -d '{"refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."}'

# Expected Response:
# {
#   "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
#   "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
# }
```

---

## 👥 **User Management Test**

### **1. Get Current User**
```bash
# Test authenticated user endpoint
curl -H "Authorization: Bearer <access_token>" \
     -H "X-Tenant-ID: <tenant_id>" \
     http://localhost:8000/api/v1/accounts/users/me/

# Expected Response:
# {
#   "id": "123e4567-e89b-12d3-a456-426614174000",
#   "email": "test@example.com",
#   "first_name": "Test",
#   "last_name": "User",
#   "tenant_id": "456e7890-e89b-12d3-a456-426614174001"
# }
```

### **2. List Users**
```bash
# Test users list endpoint
curl -H "Authorization: Bearer <access_token>" \
     -H "X-Tenant-ID: <tenant_id>" \
     http://localhost:8000/api/v1/accounts/users/

# Expected Response:
# {
#   "count": 1,
#   "next": null,
#   "previous": null,
#   "results": [...]
# }
```

---

## 💰 **Reconciliation Test**

### **1. List Transactions**
```bash
# Test transactions endpoint
curl -H "Authorization: Bearer <access_token>" \
     -H "X-Tenant-ID: <tenant_id>" \
     http://localhost:8000/api/v1/reconciliation/transactions/

# Expected Response:
# {
#   "count": 0,
#   "next": null,
#   "previous": null,
#   "results": []
# }
```

### **2. Create Transaction**
```bash
# Test transaction creation
curl -X POST \
  -H "Authorization: Bearer <access_token>" \
  -H "X-Tenant-ID: <tenant_id>" \
  -H "Content-Type: application/json" \
  -d '{
    "source": "BANK",
    "reference_no": "TXN-001",
    "amount": "100.00",
    "currency": "USD",
    "txn_date": "2024-01-01"
  }' \
  http://localhost:8000/api/v1/reconciliation/transactions/

# Expected Response:
# {
#   "id": "789e0123-e89b-12d3-a456-426614174002",
#   "source": "BANK",
#   "reference_no": "TXN-001",
#   "amount": "100.00",
#   "currency": "USD",
#   "txn_date": "2024-01-01",
#   "status": "unmatched"
# }
```

### **3. AI Reconciliation Test**
```bash
# Test AI reconciliation
curl -X POST \
  -H "Authorization: Bearer <access_token>" \
  -H "X-Tenant-ID: <tenant_id>" \
  -H "Content-Type: application/json" \
  -d '{
    "bank_transactions": [
      {"amount": 100.00, "date": "2024-01-01", "description": "Payment"}
    ],
    "invoices": [
      {"amount": 100.00, "date": "2024-01-01", "description": "Invoice #001"}
    ]
  }' \
  http://localhost:8000/api/v1/core/ai/reconcile/

# Expected Response:
# {
#   "task_id": "task-123",
#   "status": "PENDING",
#   "message": "Reconciliation task started"
# }
```

---

## 📊 **Compliance Test**

### **1. List Tax Rules**
```bash
# Test tax rules endpoint
curl -H "Authorization: Bearer <access_token>" \
     -H "X-Tenant-ID: <tenant_id>" \
     http://localhost:8000/api/v1/compliance/tax/rules/

# Expected Response:
# {
#   "count": 0,
#   "next": null,
#   "previous": null,
#   "results": []
# }
```

### **2. List Tax Categories**
```bash
# Test tax categories endpoint
curl -H "Authorization: Bearer <access_token>" \
     -H "X-Tenant-ID: <tenant_id>" \
     http://localhost:8000/api/v1/compliance/tax/categories/

# Expected Response:
# {
#   "count": 0,
#   "next": null,
#   "previous": null,
#   "results": []
# }
```

---

## 🤖 **Advisory Test**

### **1. List Insights**
```bash
# Test advisory insights endpoint
curl -H "Authorization: Bearer <access_token>" \
     -H "X-Tenant-ID: <tenant_id>" \
     http://localhost:8000/api/v1/advisory/insights/

# Expected Response:
# {
#   "count": 0,
#   "next": null,
#   "previous": null,
#   "results": []
# }
```

### **2. Get AI Suggestions**
```bash
# Test AI suggestions endpoint
curl -H "Authorization: Bearer <access_token>" \
     -H "X-Tenant-ID: <tenant_id>" \
     http://localhost:8000/api/v1/advisory/suggestions/suggestions/

# Expected Response:
# {
#   "task_id": "task-456",
#   "status": "PENDING",
#   "message": "AI suggestions task started"
# }
```

---

## 🔍 **Audit Trail Test**

### **1. List Audit Logs**
```bash
# Test audit logs endpoint
curl -H "Authorization: Bearer <access_token>" \
     -H "X-Tenant-ID: <tenant_id>" \
     http://localhost:8000/api/v1/audit-trail/logs/

# Expected Response:
# {
#   "count": 0,
#   "next": null,
#   "previous": null,
#   "results": []
# }
```

---

## 🏥 **Core & Health Test**

### **1. Health Check**
```bash
# Test basic health endpoint
curl http://localhost:8000/api/v1/core/health/

# Expected Response:
# {
#   "status": "healthy",
#   "timestamp": "2024-01-01T00:00:00Z",
#   "services": {
#     "database": "healthy",
#     "redis": "healthy",
#     "ai_engine": "healthy"
#   }
# }
```

### **2. AI Engine Health**
```bash
# Test AI engine health
curl -H "Authorization: Bearer <access_token>" \
     -H "X-Tenant-ID: <tenant_id>" \
     http://localhost:8000/api/v1/core/ai/health/

# Expected Response:
# {
#   "status": "healthy",
#   "ai_engine_url": "http://localhost:8001",
#   "response_time": "0.123s"
# }
```

---

## 🚀 **Frontend Integration Test**

### **1. Test API Client**
```typescript
// Test in browser console or React component
import { authApi, tenantApiMethods } from './lib/api';

// Test login
const loginResponse = await authApi.login({
  email: 'test@example.com',
  password: 'password123'
});
console.log('Login:', loginResponse);

// Test authenticated request
const userResponse = await tenantApiMethods.getCurrentUser();
console.log('Current User:', userResponse);

// Test transactions
const transactionsResponse = await tenantApiMethods.getTransactions();
console.log('Transactions:', transactionsResponse);
```

### **2. Test Error Handling**
```typescript
// Test unauthorized request
try {
  const response = await tenantApiMethods.getTransactions();
  console.log('Should not reach here');
} catch (error) {
  console.log('Expected error:', error.message);
}

// Test token refresh
try {
  const refreshResponse = await authApi.refresh();
  console.log('Token refreshed:', refreshResponse);
} catch (error) {
  console.log('Refresh failed:', error.message);
}
```

---

## 📊 **Performance Test**

### **1. Load Test**
```bash
# Test multiple concurrent requests
for i in {1..10}; do
  curl -H "Authorization: Bearer <access_token>" \
       -H "X-Tenant-ID: <tenant_id>" \
       http://localhost:8000/api/v1/accounts/users/me/ &
done
wait

# Check response times
time curl -H "Authorization: Bearer <access_token>" \
          -H "X-Tenant-ID: <tenant_id>" \
          http://localhost:8000/api/v1/reconciliation/transactions/
```

### **2. AI Engine Load Test**
```bash
# Test AI reconciliation with multiple requests
for i in {1..5}; do
  curl -X POST \
    -H "Authorization: Bearer <access_token>" \
    -H "X-Tenant-ID: <tenant_id>" \
    -H "Content-Type: application/json" \
    -d '{"bank_transactions": [], "invoices": []}' \
    http://localhost:8000/api/v1/core/ai/reconcile/ &
done
wait
```

---

## 🐛 **Troubleshooting**

### **Common Issues**

#### **1. CORS Errors**
```bash
# Check CORS settings
curl -H "Origin: http://localhost:3000" \
     -H "Access-Control-Request-Method: POST" \
     -H "Access-Control-Request-Headers: Content-Type" \
     -X OPTIONS \
     http://localhost:8000/api/v1/accounts/auth/login/
```

#### **2. Authentication Errors**
```bash
# Check token format
echo "Token: <access_token>"
echo "Tenant ID: <tenant_id>"

# Test with verbose output
curl -v -H "Authorization: Bearer <access_token>" \
     -H "X-Tenant-ID: <tenant_id>" \
     http://localhost:8000/api/v1/accounts/users/me/
```

#### **3. AI Engine Connection**
```bash
# Test AI engine directly
curl http://localhost:8001/health

# Test backend AI integration
curl -H "Authorization: Bearer <access_token>" \
     -H "X-Tenant-ID: <tenant_id>" \
     http://localhost:8000/api/v1/core/ai/health/
```

---

## ✅ **Success Criteria**

### **All Tests Must Pass:**
- ✅ **Authentication**: Login, refresh, logout
- ✅ **User Management**: CRUD operations
- ✅ **Reconciliation**: Transaction management, AI reconciliation
- ✅ **Compliance**: Tax rules, categories, filings
- ✅ **Advisory**: Insights, reports, suggestions
- ✅ **Audit Trail**: Log management
- ✅ **Core**: Health checks, AI integration
- ✅ **Frontend**: API client integration
- ✅ **Performance**: Response times < 2s
- ✅ **Error Handling**: Proper error responses

---

## 📋 **Test Checklist**

- [ ] **Backend running** on port 8000
- [ ] **AI Engine running** on port 8001
- [ ] **Frontend running** on port 3000
- [ ] **Database connected** and migrations applied
- [ ] **Redis connected** for Celery
- [ ] **All 200+ endpoints** accessible
- [ ] **Authentication flow** working
- [ ] **Tenant isolation** working
- [ ] **AI integration** working
- [ ] **Frontend integration** working
- [ ] **Error handling** working
- [ ] **Performance** acceptable

---

## 🎉 **Integration Complete**

When all tests pass, the Acurio platform is ready for:
- ✅ **Full-stack development**
- ✅ **Production deployment**
- ✅ **User testing**
- ✅ **Feature development**

**The frontend and backend are fully integrated and ready for use!** 🚀
