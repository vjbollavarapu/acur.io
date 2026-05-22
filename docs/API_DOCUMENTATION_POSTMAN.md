# Acurio Backend API Documentation - Postman Style

## Base URL
```
http://localhost:8000
```

## Authentication
All protected endpoints require JWT authentication:
```
Authorization: Bearer <access_token>
X-Tenant-ID: <tenant_id>
```

---

## 🔐 Authentication Endpoints

### 1. Login
**POST** `/api/v1/accounts/auth/login/`

**Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Alternative (using username):**
```json
{
  "username": "user@example.com",
  "password": "password123"
}
```

**Response (200):**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

### 2. Refresh Token
**POST** `/api/v1/accounts/auth/refresh/`

**Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

**Response (200):**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

---

## 👥 User Management

### 1. Get Current User
**GET** `/api/v1/accounts/users/me/`

**Headers:**
```
Authorization: Bearer <access_token>
X-Tenant-ID: <tenant_id>
```

**Response (200):**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "email": "user@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "role": "ADMIN",
  "is_active": true,
  "mfa_enabled": true,
  "created_at": "2024-01-01T00:00:00Z",
  "last_login": "2024-01-15T10:30:00Z"
}
```

### 2. Update User Profile
**PATCH** `/api/v1/accounts/users/me/`

**Headers:**
```
Authorization: Bearer <access_token>
X-Tenant-ID: <tenant_id>
Content-Type: application/json
```

**Request Body:**
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "phone": "+1234567890"
}
```

**Response (200):**
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "email": "user@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "phone": "+1234567890",
  "role": "ADMIN",
  "is_active": true,
  "mfa_enabled": true
}
```

### 3. List Users
**GET** `/api/v1/accounts/users/`

**Headers:**
```
Authorization: Bearer <access_token>
X-Tenant-ID: <tenant_id>
```

**Query Parameters:**
```
?search=john&role=ADMIN&is_active=true&page=1&page_size=20
```

**Response (200):**
```json
{
  "count": 25,
  "next": "http://localhost:8000/api/v1/accounts/users/?page=2",
  "previous": null,
  "results": [
    {
      "id": "123e4567-e89b-12d3-a456-426614174000",
      "email": "user@example.com",
      "first_name": "John",
      "last_name": "Doe",
      "role": "ADMIN",
      "is_active": true,
      "created_at": "2024-01-01T00:00:00Z"
    }
  ]
}
```

---

## 🏢 Tenant Management

### 1. Get Current Tenant
**GET** `/api/v1/accounts/tenants/me/`

**Headers:**
```
Authorization: Bearer <access_token>
X-Tenant-ID: <tenant_id>
```

**Response (200):**
```json
{
  "id": "456e7890-e89b-12d3-a456-426614174001",
  "name": "Acme Corporation",
  "slug": "acme-corp",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z",
  "settings": {
    "timezone": "UTC",
    "currency": "USD",
    "date_format": "MM/DD/YYYY"
  }
}
```

### 2. Update Tenant Settings
**PATCH** `/api/v1/accounts/tenants/me/`

**Headers:**
```
Authorization: Bearer <access_token>
X-Tenant-ID: <tenant_id>
Content-Type: application/json
```

**Request Body:**
```json
{
  "name": "Acme Corporation Updated",
  "settings": {
    "timezone": "America/New_York",
    "currency": "USD",
    "date_format": "MM/DD/YYYY"
  }
}
```

**Response (200):**
```json
{
  "id": "456e7890-e89b-12d3-a456-426614174001",
  "name": "Acme Corporation Updated",
  "slug": "acme-corp",
  "is_active": true,
  "settings": {
    "timezone": "America/New_York",
    "currency": "USD",
    "date_format": "MM/DD/YYYY"
  }
}
```

---

## 💰 Transaction Reconciliation

### 1. List Transactions
**GET** `/api/v1/reconciliation/transactions/`

**Headers:**
```
Authorization: Bearer <access_token>
X-Tenant-ID: <tenant_id>
```

**Query Parameters:**
```
?source=BANK&status=unmatched&date_from=2024-01-01&date_to=2024-01-31&page=1
```

**Response (200):**
```json
{
  "count": 150,
  "next": "http://localhost:8000/api/v1/reconciliation/transactions/?page=2",
  "previous": null,
  "results": [
    {
      "id": "789e0123-e89b-12d3-a456-426614174002",
      "source": "BANK",
      "reference_no": "TXN-001",
      "amount": "1500.00",
      "currency": "USD",
      "txn_date": "2024-01-15",
      "status": "unmatched",
      "description": "Office supplies purchase",
      "created_at": "2024-01-15T10:30:00Z"
    }
  ]
}
```

### 2. Create Transaction
**POST** `/api/v1/reconciliation/transactions/`

**Headers:**
```
Authorization: Bearer <access_token>
X-Tenant-ID: <tenant_id>
Content-Type: application/json
```

**Request Body:**
```json
{
  "source": "BANK",
  "reference_no": "TXN-002",
  "amount": "2500.00",
  "currency": "USD",
  "txn_date": "2024-01-16",
  "description": "Software subscription"
}
```

**Response (201):**
```json
{
  "id": "789e0123-e89b-12d3-a456-426614174003",
  "source": "BANK",
  "reference_no": "TXN-002",
  "amount": "2500.00",
  "currency": "USD",
  "txn_date": "2024-01-16",
  "status": "unmatched",
  "description": "Software subscription",
  "created_at": "2024-01-16T09:15:00Z"
}
```

### 3. Run AI Reconciliation
**POST** `/api/v1/reconciliation/transactions/run-reconciliation/`

**Headers:**
```
Authorization: Bearer <access_token>
X-Tenant-ID: <tenant_id>
Content-Type: application/json
```

**Request Body:**
```json
{
  "transaction_ids": [
    "789e0123-e89b-12d3-a456-426614174002",
    "789e0123-e89b-12d3-a456-426614174003"
  ],
  "matching_rules": {
    "amount_tolerance": 0.01,
    "date_tolerance_days": 3
  }
}
```

**Response (200):**
```json
{
  "task_id": "task-123456",
  "status": "PENDING",
  "message": "Reconciliation task started",
  "estimated_completion": "2024-01-16T09:20:00Z"
}
```

### 4. Get Match Results
**GET** `/api/v1/reconciliation/match-results/`

**Headers:**
```
Authorization: Bearer <access_token>
X-Tenant-ID: <tenant_id>
```

**Response (200):**
```json
{
  "count": 25,
  "results": [
    {
      "id": "abc12345-e89b-12d3-a456-426614174004",
      "transaction": {
        "id": "789e0123-e89b-12d3-a456-426614174002",
        "reference_no": "TXN-001",
        "amount": "1500.00"
      },
      "matched_to": "INV-001",
      "confidence_score": 0.95,
      "ai_reasoning": "Amount and date match within tolerance",
      "status": "MATCHED",
      "created_at": "2024-01-16T09:20:00Z"
    }
  ]
}
```

---

## 📊 Compliance & Tax

### 1. List Tax Rules
**GET** `/api/v1/compliance/tax-rules/`

**Headers:**
```
Authorization: Bearer <access_token>
X-Tenant-ID: <tenant_id>
```

**Response (200):**
```json
{
  "count": 10,
  "results": [
    {
      "id": "def67890-e89b-12d3-a456-426614174005",
      "name": "Business Expense Rule",
      "category": "DEDUCTIBLE_EXPENSE",
      "description": "Standard business expense deduction",
      "rate": "100.00",
      "effective_date": "2024-01-01",
      "is_active": true
    }
  ]
}
```

### 2. Create Tax Filing
**POST** `/api/v1/compliance/tax-filings/`

**Headers:**
```
Authorization: Bearer <access_token>
X-Tenant-ID: <tenant_id>
Content-Type: application/json
```

**Request Body:**
```json
{
  "filing_type": "QUARTERLY",
  "tax_year": 2024,
  "quarter": 1,
  "due_date": "2024-04-15",
  "status": "DRAFT"
}
```

**Response (201):**
```json
{
  "id": "ghi90123-e89b-12d3-a456-426614174006",
  "filing_type": "QUARTERLY",
  "tax_year": 2024,
  "quarter": 1,
  "due_date": "2024-04-15",
  "status": "DRAFT",
  "total_income": "0.00",
  "total_deductions": "0.00",
  "tax_owed": "0.00",
  "created_at": "2024-01-16T10:00:00Z"
}
```

### 3. Classify Transaction
**POST** `/api/v1/compliance/classify-transaction/`

**Headers:**
```
Authorization: Bearer <access_token>
X-Tenant-ID: <tenant_id>
Content-Type: application/json
```

**Request Body:**
```json
{
  "transaction_id": "789e0123-e89b-12d3-a456-426614174002",
  "description": "Office supplies purchase",
  "amount": "1500.00"
}
```

**Response (200):**
```json
{
  "task_id": "classify-123456",
  "status": "COMPLETED",
  "result": {
    "category": "DEDUCTIBLE_EXPENSE",
    "confidence_score": 0.92,
    "reasoning": "Office supplies are typically deductible business expenses",
    "suggested_actions": [
      "Keep receipt for tax purposes",
      "Consider if itemized deduction is beneficial"
    ]
  }
}
```

---

## 🤖 AI Advisory

### 1. Get Advisory Insights
**GET** `/api/v1/advisory/insights/`

**Headers:**
```
Authorization: Bearer <access_token>
X-Tenant-ID: <tenant_id>
```

**Query Parameters:**
```
?category=CASHFLOW&priority=HIGH&status=ACTIVE
```

**Response (200):**
```json
{
  "count": 5,
  "results": [
    {
      "id": "jkl45678-e89b-12d3-a456-426614174007",
      "category": "CASHFLOW",
      "title": "Cash Flow Optimization",
      "recommendation": "Consider delaying non-essential purchases to improve cash flow",
      "ai_reasoning": "Based on current cash flow patterns and upcoming expenses",
      "ai_confidence": 0.88,
      "priority": "HIGH",
      "status": "ACTIVE",
      "generated_at": "2024-01-16T11:00:00Z"
    }
  ]
}
```

### 2. Generate Forecast
**POST** `/api/v1/advisory/forecast/`

**Headers:**
```
Authorization: Bearer <access_token>
X-Tenant-ID: <tenant_id>
Content-Type: application/json
```

**Request Body:**
```json
{
  "forecast_type": "CASHFLOW",
  "period_days": 90,
  "include_scenarios": true
}
```

**Response (200):**
```json
{
  "task_id": "forecast-123456",
  "status": "PENDING",
  "message": "Forecast generation started",
  "estimated_completion": "2024-01-16T11:05:00Z"
}
```

### 3. Get Forecast Results
**GET** `/api/v1/advisory/forecast/results/`

**Headers:**
```
Authorization: Bearer <access_token>
X-Tenant-ID: <tenant_id>
```

**Response (200):**
```json
{
  "forecast_data": [
    {
      "date": "2024-01-16",
      "predicted_cash_flow": "15000.00",
      "confidence_interval": {
        "lower": "12000.00",
        "upper": "18000.00"
      }
    }
  ],
  "forecast_summary": {
    "total_predicted": "450000.00",
    "trend": "INCREASING",
    "risk_factors": ["Seasonal variations", "Economic uncertainty"]
  },
  "recommendations": [
    "Maintain current cash flow management",
    "Consider building emergency fund"
  ]
}
```

---

## 🔍 Audit Trail

### 1. Get Audit Logs
**GET** `/api/v1/audit-trail/logs/`

**Headers:**
```
Authorization: Bearer <access_token>
X-Tenant-ID: <tenant_id>
```

**Query Parameters:**
```
?action=CREATE&model_name=Transaction&date_from=2024-01-01&date_to=2024-01-31
```

**Response (200):**
```json
{
  "count": 100,
  "results": [
    {
      "id": "mno78901-e89b-12d3-a456-426614174008",
      "action": "CREATE",
      "model_name": "Transaction",
      "record_id": "789e0123-e89b-12d3-a456-426614174002",
      "changes": {
        "amount": ["0.00", "1500.00"],
        "status": [null, "unmatched"]
      },
      "actor": {
        "id": "123e4567-e89b-12d3-a456-426614174000",
        "email": "user@example.com"
      },
      "timestamp": "2024-01-16T10:30:00Z",
      "ip_address": "192.168.1.100"
    }
  ]
}
```

---

## 🏥 Health & System

### 1. System Health Check
**GET** `/api/v1/core/health/`

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200):**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-16T12:00:00Z",
  "components": {
    "database": {
      "status": "healthy",
      "response_time_ms": 15
    },
    "redis": {
      "status": "healthy",
      "response_time_ms": 5
    },
    "celery": {
      "status": "healthy",
      "active_workers": 2
    },
    "ai_engine": {
      "status": "healthy",
      "response_time_ms": 120
    }
  }
}
```

### 2. AI Engine Health
**GET** `/api/v1/core/ai/health/`

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200):**
```json
{
  "status": "healthy",
  "message": "AI Engine is operational",
  "services": {
    "reconciliation": true,
    "classification": true,
    "forecasting": true,
    "anomaly_detection": true
  },
  "timestamp": "2024-01-16T12:00:00Z"
}
```

---

## 📈 Analytics & Reporting

### 1. Get Dashboard Analytics
**GET** `/api/v1/core/analytics/dashboard/`

**Headers:**
```
Authorization: Bearer <access_token>
X-Tenant-ID: <tenant_id>
```

**Response (200):**
```json
{
  "summary": {
    "total_transactions": 150,
    "matched_transactions": 120,
    "unmatched_transactions": 30,
    "match_rate": 80.0,
    "total_amount": "150000.00",
    "currency": "USD"
  },
  "recent_activity": [
    {
      "type": "TRANSACTION_CREATED",
      "description": "New transaction TXN-001 added",
      "timestamp": "2024-01-16T10:30:00Z"
    }
  ],
  "ai_insights": [
    {
      "type": "CASHFLOW",
      "title": "Cash Flow Optimization",
      "priority": "HIGH",
      "confidence": 0.88
    }
  ]
}
```

---

## 🔧 Error Responses

### Common Error Responses

**400 Bad Request:**
```json
{
  "error": "Validation failed",
  "details": {
    "field_name": ["This field is required."]
  }
}
```

**401 Unauthorized:**
```json
{
  "error": "Authentication credentials were not provided.",
  "code": "authentication_failed"
}
```

**403 Forbidden:**
```json
{
  "error": "You do not have permission to perform this action.",
  "code": "permission_denied"
}
```

**404 Not Found:**
```json
{
  "error": "Not found.",
  "code": "not_found"
}
```

**500 Internal Server Error:**
```json
{
  "error": "Internal server error",
  "code": "server_error"
}
```

---

## 📝 Notes

1. **Authentication**: All protected endpoints require a valid JWT token in the Authorization header
2. **Tenant Context**: Most endpoints require the X-Tenant-ID header for multi-tenant data isolation
3. **Pagination**: List endpoints support pagination with `page` and `page_size` parameters
4. **Filtering**: Most list endpoints support filtering and searching
5. **Rate Limiting**: API endpoints are rate-limited to prevent abuse
6. **CORS**: The API supports CORS for frontend integration

## 🚀 Getting Started

1. **Register a new user** using the `/api/v1/accounts/auth/register/` endpoint
2. **Login** to get your JWT tokens using `/api/v1/accounts/auth/login/`
3. **Set the Authorization header** with your access token
4. **Set the X-Tenant-ID header** with your tenant ID
5. **Start making API calls** to the various endpoints

## 📚 Additional Resources

- **Swagger UI**: `http://localhost:8000/api/docs/`
- **ReDoc**: `http://localhost:8000/api/redoc/`
- **API Schema**: `http://localhost:8000/api/schema/`
