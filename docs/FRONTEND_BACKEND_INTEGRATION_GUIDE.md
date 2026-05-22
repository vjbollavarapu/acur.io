# 🚀 Frontend-Backend Integration Guide

## 📋 **Current Status**

### ✅ **What's Working**
- **Django Backend**: Running on `http://localhost:8000`
- **AI Engine**: Running on `http://localhost:8001`
- **Swagger UI**: Available at `http://localhost:8000/api/docs/`
- **API Structure**: Using `/api/v1/` for all endpoints

### 🔄 **API Structure Comparison**

| Component | Current Structure | Intended Structure (From API_IMPROVEMENTS_SUMMARY.md) |
|-----------|------------------|------------------------------------------------------|
| **Base URL** | `http://localhost:8000/api/v1/` | `http://localhost:8000/api/` |
| **Authentication** | `/api/v1/accounts/auth/` | `/api/public/auth/` |
| **User Management** | `/api/v1/accounts/users/` | `/api/tenant/accounts/users/` |
| **Reconciliation** | `/api/v1/reconciliation/` | `/api/tenant/reconciliation/` |
| **Compliance** | `/api/v1/compliance/` | `/api/tenant/compliance/` |
| **Advisory** | `/api/v1/advisory/` | `/api/tenant/advisory/` |
| **Core** | `/api/v1/core/` | `/api/tenant/core/` |
| **Audit Trail** | `/api/v1/audit-trail/` | `/api/tenant/audit-trail/` |

---

## 🔧 **Frontend Configuration**

### **Current API Client Setup**
The frontend API client is configured for the **current structure**:

```typescript
// apps/frontend/lib/api.ts
const API_BASE_URL = 'http://localhost:8000/api/v1';
const API_PUBLIC_URL = 'http://localhost:8000/api/v1';
const API_TENANT_URL = 'http://localhost:8000/api/v1';
```

### **Environment Variables**
Update your `.env.local` file:

```bash
# Current structure
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api/v1
NEXT_PUBLIC_API_PUBLIC_URL=http://localhost:8000/api/v1
NEXT_PUBLIC_API_TENANT_URL=http://localhost:8000/api/v1

# Intended structure (when implemented)
# NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api
# NEXT_PUBLIC_API_PUBLIC_URL=http://localhost:8000/api/public
# NEXT_PUBLIC_API_TENANT_URL=http://localhost:8000/api/tenant
```

---

## 🚀 **Integration Steps**

### **1. Test Current Backend**
```bash
# Test Django backend
curl http://localhost:8000/api/docs/

# Test AI Engine
curl http://localhost:8001/health

# Test authentication
curl -X POST http://localhost:8000/api/v1/accounts/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password"}'
```

### **2. Frontend Development**
```bash
# Start frontend development server
cd apps/frontend
npm run dev

# The frontend will connect to:
# - Backend: http://localhost:8000/api/v1/
# - AI Engine: http://localhost:8001/
```

### **3. API Testing**
Use the provided Postman documentation:
- **File**: `docs/API_DOCUMENTATION_POSTMAN.md`
- **Swagger UI**: `http://localhost:8000/api/docs/`

---

## 🔄 **Migration to Intended Structure**

### **When to Migrate**
The intended structure from `API_IMPROVEMENTS_SUMMARY.md` provides:
- **Better separation** of public vs. tenant endpoints
- **Improved security** with appropriate authentication levels
- **Cleaner URL structure** for frontend integration

### **Migration Steps**

#### **1. Backend Changes**
```python
# Update apps/backend/backend/urls.py
urlpatterns = [
    # Current structure
    path('api/v1/', include([...])),
    
    # Add intended structure
    path('api/public/', include('accounts.public_urls')),
    path('api/tenant/', include('accounts.tenant_urls')),
    path('api/public-tenant/', include('accounts.public_tenant_urls')),
]
```

#### **2. Frontend Changes**
```typescript
// Update apps/frontend/lib/api.ts
const API_BASE_URL = 'http://localhost:8000/api';
const API_PUBLIC_URL = 'http://localhost:8000/api/public';
const API_TENANT_URL = 'http://localhost:8000/api/tenant';
```

#### **3. Environment Variables**
```bash
# Update .env.local
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api
NEXT_PUBLIC_API_PUBLIC_URL=http://localhost:8000/api/public
NEXT_PUBLIC_API_TENANT_URL=http://localhost:8000/api/tenant
```

---

## 🧪 **Testing Integration**

### **1. Authentication Flow**
```typescript
// Test login
const response = await authApi.login({
  email: 'user@example.com',
  password: 'password'
});

// Check tokens
console.log('Access Token:', response.data.access);
console.log('Refresh Token:', response.data.refresh);
console.log('Tenant ID:', response.data.user.tenant_id);
```

### **2. Tenant Context**
```typescript
// Set tenant context
tenantManager.setTenantId('tenant-id-here');

// Make tenant-specific requests
const transactions = await tenantApiMethods.getReconciliationJobs();
```

### **3. AI Integration**
```typescript
// Test AI reconciliation
const reconciliationResult = await tenantApi.post('/reconciliation/transactions/run-ai-reconciliation/', {
  transaction_ids: ['txn-1', 'txn-2']
});
```

---

## 📊 **Current API Endpoints**

### **Authentication**
- `POST /api/v1/accounts/auth/login/` - User login
- `POST /api/v1/accounts/auth/refresh/` - Token refresh
- `POST /api/v1/accounts/auth/logout/` - User logout

### **User Management**
- `GET /api/v1/accounts/users/` - List users
- `GET /api/v1/accounts/users/me/` - Current user
- `PATCH /api/v1/accounts/users/me/` - Update profile

### **Reconciliation**
- `GET /api/v1/reconciliation/transactions/` - List transactions
- `POST /api/v1/reconciliation/transactions/` - Create transaction
- `POST /api/v1/reconciliation/transactions/run-ai-reconciliation/` - AI reconciliation

### **Compliance**
- `GET /api/v1/compliance/tax/rules/` - List tax rules
- `POST /api/v1/compliance/tax/rules/` - Create tax rule
- `GET /api/v1/compliance/tax/filings/` - List tax filings

### **Advisory**
- `GET /api/v1/advisory/insights/` - List insights
- `POST /api/v1/advisory/insights/` - Create insight
- `GET /api/v1/advisory/suggestions/suggestions/` - AI suggestions

### **Core**
- `GET /api/v1/core/health/` - Health check
- `GET /api/v1/core/analytics/dashboard/` - Dashboard analytics
- `POST /api/v1/core/ai/reconcile/` - AI reconciliation

---

## 🎯 **Next Steps**

### **Immediate Actions**
1. ✅ **Test current integration** with existing `/api/v1/` structure
2. ✅ **Verify frontend-backend communication**
3. ✅ **Test AI Engine integration**
4. ✅ **Validate authentication flow**

### **Future Improvements**
1. 🔄 **Implement intended API structure** from `API_IMPROVEMENTS_SUMMARY.md`
2. 🔄 **Add public tenant endpoints** for help, support, and pilot programs
3. 🔄 **Implement unified Swagger UI** at `/api/docs/`
4. 🔄 **Add rate limiting and enhanced security**

---

## 🚨 **Troubleshooting**

### **Common Issues**

#### **1. CORS Errors**
```bash
# Check CORS settings in backend
# apps/backend/backend/settings.py
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
```

#### **2. Authentication Issues**
```bash
# Check JWT token format
Authorization: Bearer <access_token>

# Check tenant context
X-Tenant-ID: <tenant_id>
```

#### **3. AI Engine Connection**
```bash
# Test AI Engine health
curl http://localhost:8001/health

# Check backend AI integration
curl http://localhost:8000/api/v1/core/ai/health/
```

---

## 📚 **Resources**

- **API Documentation**: `docs/API_DOCUMENTATION_POSTMAN.md`
- **API Improvements**: `API_IMPROVEMENTS_SUMMARY.md`
- **Swagger UI**: `http://localhost:8000/api/docs/`
- **Backend Health**: `http://localhost:8000/api/v1/core/health/`
- **AI Engine Health**: `http://localhost:8001/health`

---

## 🎉 **Summary**

The frontend-backend integration is **ready to use** with the current `/api/v1/` structure. The system provides:

- ✅ **Complete API coverage** for all business functions
- ✅ **JWT authentication** with tenant context
- ✅ **AI Engine integration** for advanced features
- ✅ **Comprehensive documentation** for development
- ✅ **Clear migration path** to improved structure

**The Acurio platform is ready for full-stack development and testing!** 🚀
