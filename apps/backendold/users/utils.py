import pyotp
import secrets
import string
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import get_user_model

User = get_user_model()


def generate_mfa_secret():
    """
    Generate a random secret for MFA
    """
    return pyotp.random_base32()


def verify_mfa_token(user, token):
    """
    Verify MFA token for user
    """
    if not user.mfa_enabled or not user.mfa_secret:
        return False
    
    totp = pyotp.TOTP(user.mfa_secret)
    return totp.verify(token, valid_window=1)


def send_mfa_email(user, token):
    """
    Send MFA token via email
    """
    subject = 'Your Acurio MFA Code'
    message = f"""
    Your MFA verification code is: {token}
    
    This code will expire in 5 minutes.
    
    If you didn't request this code, please ignore this email.
    """
    
    send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        fail_silently=False,
    )


def generate_secure_token(length=32):
    """
    Generate a secure random token
    """
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


def get_client_ip(request):
    """
    Get client IP address from request
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def log_audit_event(user, action, details=None, request=None):
    """
    Log an audit event
    """
    from .models import AuditLog
    
    audit_details = details or {}
    
    if request:
        audit_details.update({
            'ip_address': get_client_ip(request),
            'user_agent': request.META.get('HTTP_USER_AGENT', ''),
        })
    
    AuditLog.objects.create(
        user=user,
        action=action,
        details=audit_details
    )


def check_password_strength(password):
    """
    Check password strength
    """
    errors = []
    
    if len(password) < 8:
        errors.append("Password must be at least 8 characters long")
    
    if not any(c.isupper() for c in password):
        errors.append("Password must contain at least one uppercase letter")
    
    if not any(c.islower() for c in password):
        errors.append("Password must contain at least one lowercase letter")
    
    if not any(c.isdigit() for c in password):
        errors.append("Password must contain at least one digit")
    
    if not any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password):
        errors.append("Password must contain at least one special character")
    
    return errors


def validate_tenant_access(user, tenant):
    """
    Validate if user has access to a tenant
    """
    if user.role == 'superadmin':
        return True
    
    if not user.tenant:
        return False
    
    # Check if user's tenant can manage the target tenant
    return user.tenant.can_manage_tenant(tenant)


def get_user_permissions(user):
    """
    Get user permissions based on role
    """
    permissions = {
        'superadmin': [
            'users.create', 'users.read', 'users.update', 'users.delete',
            'tenants.create', 'tenants.read', 'tenants.update', 'tenants.delete',
            'audit.read', 'settings.read', 'settings.update'
        ],
        'partneradmin': [
            'users.create', 'users.read', 'users.update', 'users.delete',
            'tenants.create', 'tenants.read', 'tenants.update', 'tenants.delete',
            'audit.read', 'settings.read'
        ],
        'firmadmin': [
            'users.create', 'users.read', 'users.update', 'users.delete',
            'tenants.create', 'tenants.read', 'tenants.update', 'tenants.delete',
            'audit.read'
        ],
        'clientuser': [
            'users.read', 'users.update',
            'tenants.read'
        ]
    }
    
    return permissions.get(user.role, [])


def has_permission(user, permission):
    """
    Check if user has a specific permission
    """
    user_permissions = get_user_permissions(user)
    return permission in user_permissions
