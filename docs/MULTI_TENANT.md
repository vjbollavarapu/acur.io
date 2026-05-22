# Multi-Tenant Architecture Documentation

## 🏢 Overview

Acurio implements a sophisticated multi-tenant architecture that supports hierarchical tenant relationships with Partner → Firm → Client structure, ensuring complete data isolation and role-based access control.

## 🏗️ Tenant Hierarchy

### Hierarchical Structure

```
Partner (Root Tenant)
├── Firm 1
│   ├── Client 1
│   ├── Client 2
│   └── Client 3
├── Firm 2
│   ├── Client 4
│   └── Client 5
└── Firm 3
    └── Client 6
```

### Tenant Types

| Type | Description | Parent | Children |
|------|-------------|--------|----------|
| **Partner** | Root tenant, manages multiple firms | None | Firms |
| **Firm** | Accounting firm, manages multiple clients | Partner | Clients |
| **Client** | End client, no child tenants | Firm | None |

## 🗄️ Database Schema

### Tenant Model

```python
class Tenant(models.Model):
    TENANT_TYPE_CHOICES = [
        ('partner', 'Partner'),
        ('firm', 'Firm'),
        ('client', 'Client'),
    ]
    
    SUBSCRIPTION_PLAN_CHOICES = [
        ('basic', 'Basic'),
        ('professional', 'Professional'),
        ('enterprise', 'Enterprise'),
        ('custom', 'Custom'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    type = models.CharField(max_length=20, choices=TENANT_TYPE_CHOICES)
    logo = models.ImageField(upload_to='tenant_logos/', blank=True, null=True)
    subscription_plan = models.CharField(max_length=20, choices=SUBSCRIPTION_PLAN_CHOICES, default='basic')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='trial')
    
    # Hierarchical relationships
    parent_tenant = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='child_tenants')
    
    # Contact information
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    website = models.URLField(blank=True)
    
    # Address
    address_line1 = models.CharField(max_length=255, blank=True)
    address_line2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=100, blank=True)
    
    # Subscription details
    max_users = models.PositiveIntegerField(default=5)
    max_data_volume = models.BigIntegerField(default=1000000)  # in bytes
    
    # Settings
    settings = models.JSONField(default=dict, help_text="Tenant-specific settings")
    features = models.JSONField(default=list, help_text="Enabled features")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    trial_ends_at = models.DateTimeField(null=True, blank=True)
```

### User Model Integration

```python
class User(AbstractUser):
    ROLE_CHOICES = [
        ('superadmin', 'SuperAdmin'),
        ('partneradmin', 'PartnerAdmin'),
        ('firmadmin', 'FirmAdmin'),
        ('clientuser', 'ClientUser'),
    ]
    
    # Tenant and role fields
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.SET_NULL, null=True, blank=True, related_name='users')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='clientuser')
    
    # MFA fields
    mfa_enabled = models.BooleanField(default=False)
    mfa_secret = models.CharField(max_length=32, blank=True, null=True)
```

## 🔒 Row-Level Security

### Tenant-Aware Models

```python
class TenantAwareModel(models.Model):
    """Abstract base model that automatically adds tenant isolation"""
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='%(class)s_set')
    
    class Meta:
        abstract = True
    
    def save(self, *args, **kwargs):
        # Automatically set tenant if not already set
        if not self.tenant_id:
            current_tenant = get_current_tenant()
            if current_tenant:
                self.tenant = current_tenant
        super().save(*args, **kwargs)

class TenantAwareManager(models.Manager):
    """Manager that automatically filters by current tenant"""
    
    def get_queryset(self):
        current_tenant = get_current_tenant()
        if current_tenant:
            return super().get_queryset().filter(tenant=current_tenant)
        return super().get_queryset()
    
    def for_tenant(self, tenant):
        """Get queryset for a specific tenant"""
        return super().get_queryset().filter(tenant=tenant)
    
    def for_current_tenant(self):
        """Get queryset for current tenant"""
        current_tenant = get_current_tenant()
        if current_tenant:
            return self.for_tenant(current_tenant)
        return super().get_queryset()
```

### Usage Example

```python
class Transaction(TenantAwareModel):
    """Transaction model with automatic tenant isolation"""
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.CharField(max_length=255)
    date = models.DateTimeField()
    
    objects = TenantAwareManager()
    
    class Meta:
        db_table = 'transactions'
```

## 🌐 Tenant Context Management

### Tenant Middleware

```python
class TenantMiddleware(MiddlewareMixin):
    """Middleware to extract tenant context from headers or subdomain"""
    
    def process_request(self, request):
        tenant = None
        
        # Method 1: Extract from X-Tenant-ID header
        tenant_id = request.META.get('HTTP_X_TENANT_ID')
        if tenant_id:
            try:
                tenant = Tenant.objects.get(id=tenant_id)
            except Tenant.DoesNotExist:
                pass
        
        # Method 2: Extract from subdomain mapping
        if not tenant:
            host = request.get_host()
            subdomain = self._extract_subdomain(host)
            if subdomain:
                tenant = self._get_tenant_by_subdomain(subdomain)
        
        # Method 3: Extract from user's default tenant
        if not tenant and hasattr(request, 'user') and request.user.is_authenticated:
            tenant = request.user.tenant
        
        # Set tenant in thread-local storage
        set_current_tenant(tenant)
        request.tenant = tenant
        
        return None
```

### Thread-Local Storage

```python
import threading

# Thread-local storage for tenant context
_thread_locals = threading.local()

def get_current_tenant():
    """Get the current tenant from thread-local storage"""
    return getattr(_thread_locals, 'tenant', None)

def set_current_tenant(tenant):
    """Set the current tenant in thread-local storage"""
    _thread_locals.tenant = tenant
```

## 👥 Role-Based Access Control

### Permission Hierarchy

```python
def get_accessible_tenants(user):
    """Get tenants that the user can access"""
    if not user.is_authenticated:
        return Tenant.objects.none()
    
    # SuperAdmin can access all tenants
    if user.role == 'superadmin':
        return Tenant.objects.all()
    
    # PartnerAdmin can access their tenant and child tenants
    if user.role == 'partneradmin' and user.tenant:
        accessible_tenants = [user.tenant]
        accessible_tenants.extend(user.tenant.get_all_child_tenants())
        return Tenant.objects.filter(id__in=[t.id for t in accessible_tenants])
    
    # FirmAdmin can access their tenant and child tenants
    if user.role == 'firmadmin' and user.tenant:
        accessible_tenants = [user.tenant]
        accessible_tenants.extend(user.tenant.get_all_child_tenants())
        return Tenant.objects.filter(id__in=[t.id for t in accessible_tenants])
    
    # ClientUser can only access their own tenant
    if user.role == 'clientuser' and user.tenant:
        return Tenant.objects.filter(id=user.tenant.id)
    
    return Tenant.objects.none()
```

### Tenant Management Permissions

```python
def check_tenant_permission(user, tenant, required_roles=None):
    """Check if user has permission for the tenant"""
    if not user.is_authenticated:
        return False
    
    # SuperAdmin can access any tenant
    if user.role == 'superadmin':
        return True
    
    # Check if user belongs to the tenant
    if user.tenant != tenant:
        return False
    
    # Check role permissions
    if required_roles:
        return user.role in required_roles
    
    return True
```

## 🔧 API Endpoints

### SuperAdmin Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/tenants/superadmin/` | List all tenants |
| POST | `/api/tenants/superadmin/` | Create new tenant |
| GET | `/api/tenants/superadmin/{id}/` | Get tenant details |
| PUT | `/api/tenants/superadmin/{id}/` | Update tenant |
| DELETE | `/api/tenants/superadmin/{id}/` | Delete tenant |

### PartnerAdmin Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/tenants/partner/` | List firms under partner |
| POST | `/api/tenants/partner/` | Create new firm |
| GET | `/api/tenants/partner/{id}/` | Get firm details |
| PUT | `/api/tenants/partner/{id}/` | Update firm |
| DELETE | `/api/tenants/partner/{id}/` | Delete firm |

### FirmAdmin Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/tenants/firm/` | List clients under firm |
| POST | `/api/tenants/firm/` | Create new client |
| GET | `/api/tenants/firm/{id}/` | Get client details |
| PUT | `/api/tenants/firm/{id}/` | Update client |
| DELETE | `/api/tenants/firm/{id}/` | Delete client |

### Tenant Context Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/tenants/context/` | Get current user's tenant context |
| POST | `/api/tenants/switch/{tenant_id}/` | Switch tenant context |
| GET | `/api/tenants/{id}/hierarchy/` | Get tenant hierarchy |
| GET | `/api/tenants/{id}/stats/` | Get tenant statistics |

## 📊 Tenant Management

### Creating Tenants

#### 1. Create Partner (SuperAdmin only)

```bash
curl -X POST http://localhost:8000/api/tenants/superadmin/ \
  -H "Authorization: Bearer <superadmin_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "New Partner",
    "type": "partner",
    "email": "partner@example.com",
    "subscription_plan": "enterprise",
    "max_users": 100
  }'
```

#### 2. Create Firm (PartnerAdmin)

```bash
curl -X POST http://localhost:8000/api/tenants/partner/ \
  -H "Authorization: Bearer <partneradmin_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "New Firm",
    "type": "firm",
    "email": "firm@example.com",
    "subscription_plan": "professional",
    "max_users": 50
  }'
```

#### 3. Create Client (FirmAdmin)

```bash
curl -X POST http://localhost:8000/api/tenants/firm/ \
  -H "Authorization: Bearer <firmadmin_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "New Client",
    "type": "client",
    "email": "client@example.com",
    "subscription_plan": "basic",
    "max_users": 10
  }'
```

### Tenant Context Management

#### Get Current Context

```bash
curl -X GET http://localhost:8000/api/tenants/context/ \
  -H "Authorization: Bearer <access_token>"
```

Response:
```json
{
  "user": {
    "id": 1,
    "email": "user@example.com",
    "role": "partneradmin",
    "tenant_id": "123e4567-e89b-12d3-a456-426614174000"
  },
  "current_tenant": {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "name": "Demo Partner",
    "type": "partner",
    "subscription_plan": "enterprise"
  },
  "accessible_tenants": [
    {
      "id": "123e4567-e89b-12d3-a456-426614174000",
      "name": "Demo Partner",
      "type": "partner"
    },
    {
      "id": "456e7890-e89b-12d3-a456-426614174001",
      "name": "Demo Firm",
      "type": "firm"
    }
  ]
}
```

#### Switch Tenant Context

```bash
curl -X POST http://localhost:8000/api/tenants/switch/456e7890-e89b-12d3-a456-426614174001/ \
  -H "Authorization: Bearer <access_token>"
```

### Tenant Hierarchy

#### Get Tenant Hierarchy

```bash
curl -X GET http://localhost:8000/api/tenants/123e4567-e89b-12d3-a456-426614174000/hierarchy/ \
  -H "Authorization: Bearer <access_token>"
```

Response:
```json
{
  "hierarchy": [
    {
      "id": "123e4567-e89b-12d3-a456-426614174000",
      "name": "Demo Partner",
      "type": "partner"
    },
    {
      "id": "456e7890-e89b-12d3-a456-426614174001",
      "name": "Demo Firm",
      "type": "firm",
      "parent_tenant": "123e4567-e89b-12d3-a456-426614174000"
    },
    {
      "id": "789e0123-e89b-12d3-a456-426614174002",
      "name": "Demo Client",
      "type": "client",
      "parent_tenant": "456e7890-e89b-12d3-a456-426614174001"
    }
  ],
  "current_tenant": {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "name": "Demo Partner",
    "type": "partner"
  }
}
```

## 🔍 Tenant Detection Methods

### 1. Header-Based Detection

```bash
curl -X GET http://localhost:8000/api/tenants/context/ \
  -H "Authorization: Bearer <access_token>" \
  -H "X-Tenant-ID: 123e4567-e89b-12d3-a456-426614174000"
```

### 2. Subdomain-Based Detection

```bash
# Access via subdomain
curl -X GET http://partner1.localhost:8000/api/tenants/context/ \
  -H "Authorization: Bearer <access_token>"
```

### 3. User Default Tenant

If no header or subdomain is provided, the system uses the user's default tenant.

## 📈 Tenant Statistics

### Get Tenant Stats

```bash
curl -X GET http://localhost:8000/api/tenants/123e4567-e89b-12d3-a456-426614174000/stats/ \
  -H "Authorization: Bearer <access_token>"
```

Response:
```json
{
  "total_users": 25,
  "child_tenants_count": 3,
  "tenant_type": "partner",
  "subscription_plan": "enterprise",
  "status": "active",
  "created_at": "2024-01-01T00:00:00Z"
}
```

## 🛡️ Security Considerations

### Data Isolation

1. **Row-Level Security**: All tenant-aware models automatically filter by tenant
2. **Query Filtering**: TenantAwareManager ensures data isolation
3. **Permission Checks**: Role-based access control for tenant operations
4. **Audit Logging**: All tenant operations are logged

### Best Practices

1. **Always use tenant-aware models** for multi-tenant data
2. **Implement proper permission checks** for tenant operations
3. **Use the tenant middleware** for automatic context detection
4. **Log all tenant-related operations** for audit purposes
5. **Validate tenant access** before performing operations

## 🔧 Configuration

### Django Settings

```python
# Tenant middleware
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'tenants.middleware.TenantMiddleware',  # Add tenant middleware
    'users.middleware.RoleBasedPermissionsMiddleware',
    'users.middleware.AuditLoggingMiddleware',
    'users.middleware.MFAMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# Custom user model
AUTH_USER_MODEL = 'users.User'
```

### Environment Variables

```env
# Tenant configuration
DEFAULT_TENANT_TYPE=client
MAX_TENANT_HIERARCHY_DEPTH=3
TENANT_ISOLATION_ENABLED=True
```

## 🧪 Testing

### Test Tenant Creation

```python
# Create test tenants
python manage.py create_tenant_data
```

### Test Tenant Context

```python
# Test tenant switching
from tenants.middleware import set_current_tenant
from tenants.models import Tenant

tenant = Tenant.objects.get(name='Demo Partner')
set_current_tenant(tenant)

# Now all queries will be filtered by this tenant
transactions = Transaction.objects.all()  # Only returns tenant's transactions
```

---

*This documentation covers the complete multi-tenant architecture implementation and usage.*
