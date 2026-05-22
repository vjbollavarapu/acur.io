# Acurio Authentication System

## Overview

The Acurio authentication system provides comprehensive security features including JWT authentication, role-based permissions, multi-factor authentication (MFA), password reset functionality, and audit logging.

## Features Implemented

### 1. JWT Authentication
- **Login**: Custom JWT token generation with user context
- **Refresh**: Token refresh mechanism
- **Logout**: Token blacklisting for secure logout
- **Registration**: User registration with tenant assignment

### 2. Role-Based Permissions
- **SuperAdmin**: Full system access
- **PartnerAdmin**: Partner tenant and child management
- **FirmAdmin**: Firm tenant and child management
- **ClientUser**: Limited to own tenant access

### 3. Multi-Factor Authentication (MFA)
- **Authenticator App**: TOTP-based MFA with QR code generation
- **Email MFA**: Email-based verification codes
- **MFA Enforcement**: Middleware for sensitive operations

### 4. Password Reset
- **Email-based**: Secure password reset via email
- **Token-based**: Time-limited reset tokens
- **Audit Logging**: All password reset attempts logged

### 5. Audit Logging
- **Login/Logout**: All authentication events
- **Sensitive Actions**: Password changes, MFA setup, etc.
- **Permission Denials**: Failed access attempts
- **IP Tracking**: Request IP and user agent logging

## API Endpoints

### Authentication
```
POST /api/users/auth/login/          # JWT Login
POST /api/users/auth/refresh/        # Refresh JWT token
POST /api/users/auth/logout/         # Logout (blacklist token)
POST /api/users/auth/register/       # User registration
```

### Password Reset
```
POST /api/users/auth/password-reset/         # Request password reset
POST /api/users/auth/password-reset-confirm/ # Confirm password reset
```

### Multi-Factor Authentication
```
POST /api/users/auth/mfa-setup/      # Setup MFA (authenticator/email)
POST /api/users/auth/mfa-verify/     # Verify MFA token
POST /api/users/auth/mfa-disable/    # Disable MFA
```

### User Profile
```
GET  /api/users/auth/profile/        # Get user profile
PUT  /api/users/auth/profile/update/ # Update user profile
```

## Usage Examples

### 1. User Login
```bash
curl -X POST http://localhost:8000/api/users/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "superadmin@acurio.com",
    "password": "admin123"
  }'
```

Response:
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "user": {
    "id": 1,
    "email": "superadmin@acurio.com",
    "role": "superadmin",
    "tenant": null,
    "mfa_enabled": false
  }
}
```

### 2. MFA Setup (Authenticator App)
```bash
curl -X POST http://localhost:8000/api/users/auth/mfa-setup/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "mfa_type": "authenticator"
  }'
```

Response:
```json
{
  "secret": "JBSWY3DPEHPK3PXP",
  "qr_code": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAA...",
  "message": "MFA setup successful. Scan QR code with authenticator app."
}
```

### 3. Password Reset Request
```bash
curl -X POST http://localhost:8000/api/users/auth/password-reset/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com"
  }'
```

### 4. Get User Profile
```bash
curl -X GET http://localhost:8000/api/users/auth/profile/ \
  -H "Authorization: Bearer <access_token>"
```

## Middleware

### 1. RoleBasedPermissionsMiddleware
- Enforces role-based access control
- Maps endpoints to required permissions
- Logs permission denials

### 2. AuditLoggingMiddleware
- Logs sensitive actions (DELETE, PUT, PATCH)
- Tracks request data (filtered for sensitive fields)
- Records IP addresses and user agents

### 3. MFAMiddleware
- Enforces MFA for sensitive operations
- Checks MFA verification status
- Blocks access if MFA required but not verified

## Security Features

### 1. JWT Security
- Access tokens expire in 60 minutes
- Refresh tokens expire in 7 days
- Token rotation on refresh
- Blacklisting on logout

### 2. Password Security
- Django's built-in password validation
- Custom password strength checking
- Secure password reset tokens

### 3. MFA Security
- TOTP-based authenticator app support
- Email-based verification codes
- MFA enforcement for sensitive operations

### 4. Audit Security
- Comprehensive logging of all security events
- IP address and user agent tracking
- Sensitive data filtering in logs

## Test Users

Run the management command to create test users:
```bash
python manage.py create_auth_data
```

Test users created:
- **SuperAdmin**: `superadmin@acurio.com` / `admin123`
- **PartnerAdmin**: `partneradmin@acurio.com` / `admin123`
- **FirmAdmin**: `firmadmin@acurio.com` / `admin123`
- **ClientUser**: `clientuser@acurio.com` / `admin123`
- **MFA User**: `mfa@acurio.com` / `admin123` (MFA enabled)

## Environment Variables

Add these to your `.env` file:
```env
# Email settings
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@acurio.com
FRONTEND_URL=http://localhost:3000
```

## Database Models

### User Model
- Extended with tenant and role fields
- MFA support (enabled/disabled, secret)
- Audit logging integration

### UserSession Model
- Tracks active user sessions
- IP address and user agent logging
- Session expiration management

### AuditLog Model
- Comprehensive audit trail
- Action categorization
- Request details logging

## Permissions System

### Permission Levels
- **SuperAdmin**: All permissions
- **PartnerAdmin**: Partner and child tenant management
- **FirmAdmin**: Firm and child tenant management
- **ClientUser**: Read-only access to own tenant

### Permission Mapping
```python
PERMISSION_MAPPINGS = {
    '/api/users/': {
        'GET': 'users.read',
        'POST': 'users.create',
        'PUT': 'users.update',
        'DELETE': 'users.delete',
    },
    '/api/tenants/': {
        'GET': 'tenants.read',
        'POST': 'tenants.create',
        'PUT': 'tenants.update',
        'DELETE': 'tenants.delete',
    },
    # ... more mappings
}
```

## Best Practices

1. **Always use HTTPS** in production
2. **Set strong email credentials** for password reset
3. **Enable MFA** for all admin users
4. **Monitor audit logs** regularly
5. **Use environment variables** for sensitive configuration
6. **Implement rate limiting** for authentication endpoints
7. **Regular security audits** of the authentication system

## Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all packages are installed (`pip install -r requirements.txt`)
2. **Email Issues**: Check email configuration in settings
3. **MFA Issues**: Verify pyotp and qrcode packages are installed
4. **Permission Issues**: Check middleware order in settings
5. **Token Issues**: Verify JWT settings and secret key

### Debug Mode
Enable debug logging in settings:
```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'loggers': {
        'users': {
            'handlers': ['console'],
            'level': 'DEBUG',
        },
    },
}
```

This authentication system provides enterprise-grade security for the Acurio platform with comprehensive audit trails and role-based access control.
