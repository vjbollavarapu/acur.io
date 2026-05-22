# API Documentation

## 🌐 Overview

The Acurio API provides comprehensive endpoints for authentication, tenant management, user management, and business operations. All endpoints follow RESTful conventions and return JSON responses.

## 🔗 Base URL

- **Development**: `http://localhost:8000/api/`
- **Production**: `https://api.acurio.com/api/`

## 🔐 Authentication

All protected endpoints require JWT authentication via the `Authorization` header:

```
Authorization: Bearer <access_token>
```

### Getting Access Token

```bash
curl -X POST http://localhost:8000/api/users/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "superadmin@acurio.com",
    "password": "admin123"
  }'
```

## 📚 API Endpoints

### Authentication Endpoints

#### Login
```http
POST /api/users/auth/login/
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "role": "superadmin",
    "tenant": "Demo Partner",
    "mfa_enabled": false
  }
}
```

#### Refresh Token
```http
POST /api/users/auth/refresh/
```

**Request Body:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

#### Logout
```http
POST /api/users/auth/logout/
```

**Request Body:**
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

#### Register
```http
POST /api/users/auth/register/
```

**Request Body:**
```json
{
  "username": "newuser",
  "email": "newuser@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "password": "password123",
  "password_confirm": "password123",
  "tenant": "tenant-uuid",
  "role": "clientuser"
}
```

### Password Reset Endpoints

#### Request Password Reset
```http
POST /api/users/auth/password-reset/
```

**Request Body:**
```json
{
  "email": "user@example.com"
}
```

#### Confirm Password Reset
```http
POST /api/users/auth/password-reset-confirm/
```

**Request Body:**
```json
{
  "uid": "base64-encoded-user-id",
  "token": "password-reset-token",
  "new_password": "newpassword123",
  "new_password_confirm": "newpassword123"
}
```

### MFA Endpoints

#### Setup MFA
```http
POST /api/users/auth/mfa-setup/
```

**Request Body:**
```json
{
  "mfa_type": "authenticator"  // or "email"
}
```

**Response (Authenticator):**
```json
{
  "secret": "JBSWY3DPEHPK3PXP",
  "qr_code": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA...",
  "message": "MFA setup successful. Scan QR code with authenticator app."
}
```

#### Verify MFA
```http
POST /api/users/auth/mfa-verify/
```

**Request Body:**
```json
{
  "token": "123456"
}
```

#### Disable MFA
```http
POST /api/users/auth/mfa-disable/
```

### Profile Endpoints

#### Get User Profile
```http
GET /api/users/auth/profile/
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "role": "superadmin",
  "tenant": "Demo Partner",
  "mfa_enabled": false,
  "is_verified": true,
  "created_at": "2024-01-01T00:00:00Z",
  "last_login": "2024-01-01T12:00:00Z"
}
```

#### Update Profile
```http
PUT /api/users/auth/profile/update/
```

**Request Body:**
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "phone": "+1234567890"
}
```

### Tenant Management Endpoints

#### SuperAdmin Tenant Management

##### List All Tenants
```http
GET /api/tenants/superadmin/
```

**Response:**
```json
{
  "count": 10,
  "next": "http://localhost:8000/api/tenants/superadmin/?page=2",
  "previous": null,
  "results": [
    {
      "id": "123e4567-e89b-12d3-a456-426614174000",
      "name": "Demo Partner",
      "type": "partner",
      "type_display": "Partner",
      "subscription_plan": "enterprise",
      "status": "active",
      "user_count": 25,
      "child_tenants_count": 3,
      "created_at": "2024-01-01T00:00:00Z"
    }
  ]
}
```

##### Create Tenant
```http
POST /api/tenants/superadmin/
```

**Request Body:**
```json
{
  "name": "New Partner",
  "type": "partner",
  "email": "partner@example.com",
  "subscription_plan": "enterprise",
  "max_users": 100,
  "phone": "+1234567890",
  "address_line1": "123 Main St",
  "city": "New York",
  "state": "NY",
  "postal_code": "10001",
  "country": "USA"
}
```

##### Get Tenant Details
```http
GET /api/tenants/superadmin/{tenant_id}/
```

##### Update Tenant
```http
PUT /api/tenants/superadmin/{tenant_id}/
```

##### Delete Tenant
```http
DELETE /api/tenants/superadmin/{tenant_id}/
```

#### PartnerAdmin Tenant Management

##### List Firms
```http
GET /api/tenants/partner/
```

##### Create Firm
```http
POST /api/tenants/partner/
```

**Request Body:**
```json
{
  "name": "New Firm",
  "type": "firm",
  "email": "firm@example.com",
  "subscription_plan": "professional",
  "max_users": 50
}
```

#### FirmAdmin Tenant Management

##### List Clients
```http
GET /api/tenants/firm/
```

##### Create Client
```http
POST /api/tenants/firm/
```

**Request Body:**
```json
{
  "name": "New Client",
  "type": "client",
  "email": "client@example.com",
  "subscription_plan": "basic",
  "max_users": 10
}
```

### Tenant Context Endpoints

#### Get Tenant Context
```http
GET /api/tenants/context/
```

**Response:**
```json
{
  "user": {
    "id": 1,
    "email": "user@example.com",
    "role": "partneradmin",
    "tenant_id": "123e4567-e89b-12d3-a456-426614174000"
  },
  "accessible_tenants": [
    {
      "id": "123e4567-e89b-12d3-a456-426614174000",
      "name": "Demo Partner",
      "type": "partner"
    }
  ],
  "current_tenant": {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "name": "Demo Partner",
    "type": "partner"
  }
}
```

#### Switch Tenant Context
```http
POST /api/tenants/switch/{tenant_id}/
```

#### Get Tenant Hierarchy
```http
GET /api/tenants/{tenant_id}/hierarchy/
```

#### Get Tenant Statistics
```http
GET /api/tenants/{tenant_id}/stats/
```

### User Management Endpoints

#### List Tenant Users
```http
GET /api/tenants/{tenant_id}/users/
```

**Response:**
```json
{
  "count": 5,
  "results": [
    {
      "id": "456e7890-e89b-12d3-a456-426614174001",
      "user": {
        "id": 1,
        "email": "user@example.com",
        "first_name": "John",
        "last_name": "Doe"
      },
      "role": "partneradmin",
      "is_active": true,
      "joined_at": "2024-01-01T00:00:00Z"
    }
  ]
}
```

#### Add User to Tenant
```http
POST /api/tenants/{tenant_id}/users/
```

**Request Body:**
```json
{
  "user": "user-uuid",
  "role": "clientuser"
}
```

#### Update Tenant User
```http
PUT /api/tenants/{tenant_id}/users/{user_id}/
```

#### Remove User from Tenant
```http
DELETE /api/tenants/{tenant_id}/users/{user_id}/
```

### Health Check Endpoints

#### API Health Check
```http
GET /api/health/
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T12:00:00Z",
  "version": "1.0.0",
  "database": "connected",
  "redis": "connected"
}
```

#### API Information
```http
GET /api/info/
```

**Response:**
```json
{
  "name": "Acurio API",
  "version": "1.0.0",
  "description": "AI-powered reconciliation and compliance platform",
  "documentation": "http://localhost:8000/api/docs/",
  "endpoints": {
    "authentication": "/api/users/auth/",
    "tenants": "/api/tenants/",
    "users": "/api/users/",
    "health": "/api/health/"
  }
}
```

## 📊 Response Formats

### Success Response
```json
{
  "data": { ... },
  "message": "Operation successful"
}
```

### Error Response
```json
{
  "error": "Error message",
  "details": { ... },
  "code": "ERROR_CODE"
}
```

### Pagination Response
```json
{
  "count": 100,
  "next": "http://localhost:8000/api/endpoint/?page=3",
  "previous": "http://localhost:8000/api/endpoint/?page=1",
  "results": [ ... ]
}
```

## 🔍 Query Parameters

### Pagination
- `page`: Page number (default: 1)
- `page_size`: Items per page (default: 20, max: 100)

### Filtering
- `search`: Search term for text fields
- `ordering`: Sort by field (prefix with `-` for descending)
- `filter_field`: Filter by specific field value

### Examples
```bash
# Pagination
GET /api/tenants/?page=2&page_size=10

# Search
GET /api/tenants/?search=partner

# Ordering
GET /api/tenants/?ordering=-created_at

# Filtering
GET /api/tenants/?type=partner&status=active
```

## 🚨 Error Codes

| Code | Description | HTTP Status |
|------|-------------|-------------|
| `AUTHENTICATION_REQUIRED` | Authentication required | 401 |
| `INVALID_CREDENTIALS` | Invalid login credentials | 401 |
| `TOKEN_EXPIRED` | JWT token expired | 401 |
| `PERMISSION_DENIED` | Insufficient permissions | 403 |
| `MFA_REQUIRED` | MFA verification required | 403 |
| `TENANT_NOT_FOUND` | Tenant not found | 404 |
| `USER_NOT_FOUND` | User not found | 404 |
| `VALIDATION_ERROR` | Request validation failed | 400 |
| `RATE_LIMIT_EXCEEDED` | Too many requests | 429 |
| `SERVER_ERROR` | Internal server error | 500 |

## 🔧 Rate Limiting

API endpoints are rate-limited to prevent abuse:

- **Authentication endpoints**: 5 requests per minute
- **General endpoints**: 100 requests per minute
- **File upload endpoints**: 10 requests per minute

Rate limit headers are included in responses:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1640995200
```

## 📝 Request/Response Examples

### Complete Authentication Flow

```bash
# 1. Login
curl -X POST http://localhost:8000/api/users/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "superadmin@acurio.com",
    "password": "admin123"
  }'

# 2. Use access token for API calls
curl -X GET http://localhost:8000/api/tenants/context/ \
  -H "Authorization: Bearer <access_token>"

# 3. Refresh token when needed
curl -X POST http://localhost:8000/api/users/auth/refresh/ \
  -H "Content-Type: application/json" \
  -d '{
    "refresh": "<refresh_token>"
  }'

# 4. Logout
curl -X POST http://localhost:8000/api/users/auth/logout/ \
  -H "Content-Type: application/json" \
  -d '{
    "refresh": "<refresh_token>"
  }'
```

### Tenant Management Flow

```bash
# 1. Create partner (SuperAdmin)
curl -X POST http://localhost:8000/api/tenants/superadmin/ \
  -H "Authorization: Bearer <superadmin_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "New Partner",
    "type": "partner",
    "email": "partner@example.com",
    "subscription_plan": "enterprise"
  }'

# 2. Create firm (PartnerAdmin)
curl -X POST http://localhost:8000/api/tenants/partner/ \
  -H "Authorization: Bearer <partneradmin_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "New Firm",
    "type": "firm",
    "email": "firm@example.com",
    "subscription_plan": "professional"
  }'

# 3. Create client (FirmAdmin)
curl -X POST http://localhost:8000/api/tenants/firm/ \
  -H "Authorization: Bearer <firmadmin_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "New Client",
    "type": "client",
    "email": "client@example.com",
    "subscription_plan": "basic"
  }'
```

## 📖 API Documentation

Interactive API documentation is available at:
- **Swagger UI**: `http://localhost:8000/api/docs/`
- **ReDoc**: `http://localhost:8000/api/redoc/`
- **OpenAPI Schema**: `http://localhost:8000/api/schema/`

## 🧪 Testing

### Test Users

| Role | Email | Password | Description |
|------|-------|----------|-------------|
| SuperAdmin | superadmin@acurio.com | admin123 | Platform administrator |
| PartnerAdmin | partneradmin@acurio.com | admin123 | Partner-level management |
| FirmAdmin | firmadmin@acurio.com | admin123 | Firm-level operations |
| ClientUser | clientuser@acurio.com | admin123 | Client-specific access |

### Postman Collection

A Postman collection is available for testing all API endpoints. Import the collection and set up environment variables for easy testing.

---

*This documentation covers all available API endpoints with examples and usage instructions.*
