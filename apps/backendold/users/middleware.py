from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from django.contrib.auth import get_user_model
from .utils import log_audit_event, has_permission
from .models import AuditLog
import json

User = get_user_model()


class RoleBasedPermissionsMiddleware(MiddlewareMixin):
    """
    Middleware to enforce role-based permissions
    """
    
    # Define permission mappings for different endpoints
    PERMISSION_MAPPINGS = {
        # User management
        '/api/users/': {
            'GET': 'users.read',
            'POST': 'users.create',
            'PUT': 'users.update',
            'PATCH': 'users.update',
            'DELETE': 'users.delete',
        },
        # Tenant management
        '/api/tenants/': {
            'GET': 'tenants.read',
            'POST': 'tenants.create',
            'PUT': 'tenants.update',
            'PATCH': 'tenants.update',
            'DELETE': 'tenants.delete',
        },
        # Audit logs
        '/api/audit/': {
            'GET': 'audit.read',
        },
        # Settings
        '/api/settings/': {
            'GET': 'settings.read',
            'PUT': 'settings.update',
            'PATCH': 'settings.update',
        },
    }
    
    def process_request(self, request):
        """
        Check permissions before processing request
        """
        # Skip permission check for certain paths
        if self._should_skip_permission_check(request):
            return None
        
        # Only check authenticated users
        if not request.user.is_authenticated:
            return None
        
        # Get the required permission for this endpoint
        required_permission = self._get_required_permission(request)
        
        if required_permission and not has_permission(request.user, required_permission):
            # Log permission denied event
            log_audit_event(
                user=request.user,
                action='PERMISSION_DENIED',
                details={
                    'endpoint': request.path,
                    'method': request.method,
                    'required_permission': required_permission,
                    'user_role': request.user.role,
                },
                request=request
            )
            
            return JsonResponse({
                'error': 'Permission denied',
                'message': f'You do not have permission to {required_permission}',
                'required_permission': required_permission,
                'user_role': request.user.role
            }, status=403)
        
        return None
    
    def _should_skip_permission_check(self, request):
        """
        Determine if permission check should be skipped
        """
        skip_paths = [
            '/api/auth/login/',
            '/api/auth/register/',
            '/api/auth/refresh/',
            '/api/auth/password-reset/',
            '/api/auth/password-reset-confirm/',
            '/api/health/',
            '/api/docs/',
            '/api/schema/',
            '/api/redoc/',
        ]
        
        return any(request.path.startswith(path) for path in skip_paths)
    
    def _get_required_permission(self, request):
        """
        Get the required permission for the current request
        """
        path = request.path
        method = request.method
        
        # Check exact path matches first
        if path in self.PERMISSION_MAPPINGS:
            return self.PERMISSION_MAPPINGS[path].get(method)
        
        # Check prefix matches
        for prefix, methods in self.PERMISSION_MAPPINGS.items():
            if path.startswith(prefix):
                return methods.get(method)
        
        return None


class AuditLoggingMiddleware(MiddlewareMixin):
    """
    Middleware to log sensitive actions
    """
    
    SENSITIVE_ACTIONS = [
        'DELETE',
        'PUT',
        'PATCH',
    ]
    
    SENSITIVE_ENDPOINTS = [
        '/api/users/',
        '/api/tenants/',
        '/api/auth/',
        '/api/settings/',
    ]
    
    def process_response(self, request, response):
        """
        Log sensitive actions after processing
        """
        # Only log for authenticated users
        if not request.user.is_authenticated:
            return response
        
        # Check if this is a sensitive action
        if self._is_sensitive_action(request):
            # Get request data (be careful with sensitive data)
            request_data = self._get_safe_request_data(request)
            
            # Log the action
            log_audit_event(
                user=request.user,
                action='SENSITIVE_ACTION',
                details={
                    'endpoint': request.path,
                    'method': request.method,
                    'status_code': response.status_code,
                    'request_data': request_data,
                },
                request=request
            )
        
        return response
    
    def _is_sensitive_action(self, request):
        """
        Check if the request is a sensitive action
        """
        # Check method
        if request.method in self.SENSITIVE_ACTIONS:
            return True
        
        # Check endpoint
        if any(request.path.startswith(endpoint) for endpoint in self.SENSITIVE_ENDPOINTS):
            return True
        
        return False
    
    def _get_safe_request_data(self, request):
        """
        Get request data while filtering out sensitive information
        """
        sensitive_fields = ['password', 'token', 'secret', 'key', 'mfa_secret']
        
        try:
            if request.method in ['POST', 'PUT', 'PATCH']:
                data = request.data.copy() if hasattr(request, 'data') else {}
                
                # Filter out sensitive fields
                for field in sensitive_fields:
                    if field in data:
                        data[field] = '***REDACTED***'
                
                return data
        except:
            pass
        
        return {}


class MFAMiddleware(MiddlewareMixin):
    """
    Middleware to enforce MFA for sensitive operations
    """
    
    MFA_REQUIRED_ENDPOINTS = [
        '/api/users/',
        '/api/tenants/',
        '/api/settings/',
        '/api/auth/password-change/',
    ]
    
    def process_request(self, request):
        """
        Check MFA requirement
        """
        # Skip MFA check for certain paths
        if self._should_skip_mfa_check(request):
            return None
        
        # Only check authenticated users
        if not request.user.is_authenticated:
            return None
        
        # Check if user has MFA enabled
        if not request.user.mfa_enabled:
            return None
        
        # Check if this endpoint requires MFA
        if not self._requires_mfa(request):
            return None
        
        # Check if MFA has been verified in this session
        if not self._is_mfa_verified(request):
            return JsonResponse({
                'error': 'MFA verification required',
                'message': 'This action requires multi-factor authentication',
                'mfa_required': True
            }, status=403)
        
        return None
    
    def _should_skip_mfa_check(self, request):
        """
        Determine if MFA check should be skipped
        """
        skip_paths = [
            '/api/auth/login/',
            '/api/auth/register/',
            '/api/auth/refresh/',
            '/api/auth/mfa-verify/',
            '/api/auth/mfa-setup/',
            '/api/health/',
            '/api/docs/',
            '/api/schema/',
            '/api/redoc/',
        ]
        
        return any(request.path.startswith(path) for path in skip_paths)
    
    def _requires_mfa(self, request):
        """
        Check if the current request requires MFA
        """
        # Check endpoint
        if any(request.path.startswith(endpoint) for endpoint in self.MFA_REQUIRED_ENDPOINTS):
            return True
        
        # Check method
        if request.method in ['DELETE', 'PUT', 'PATCH']:
            return True
        
        return False
    
    def _is_mfa_verified(self, request):
        """
        Check if MFA has been verified in this session
        """
        # This is a simplified implementation
        # In a real application, you might store MFA verification status in session or cache
        return getattr(request, 'mfa_verified', False)
