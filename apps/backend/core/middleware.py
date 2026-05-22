"""
Multi-tenancy middleware for Row-Based Multi-Tenancy (RLS).

Implements tenant context resolution, data isolation, and permission enforcement.
"""

import uuid
import logging
from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from django.core.exceptions import PermissionDenied
from django.db import connection
from django.conf import settings
from django.contrib.auth.models import AnonymousUser

logger = logging.getLogger(__name__)


class TenantMiddleware(MiddlewareMixin):
    """
    Middleware to resolve and set tenant context for each request.
    
    This middleware:
    1. Extracts tenant_id from request headers or user context
    2. Validates tenant access for the authenticated user
    3. Sets tenant context in request object
    """
    
    def process_request(self, request):
        """Process the request to set tenant context."""
        print(f"TenantMiddleware processing request: {request.method} {request.path}")
        print(f"User: {request.user}, is_authenticated: {request.user.is_authenticated}")
        
        # Skip for anonymous users
        if isinstance(request.user, AnonymousUser):
            print("Skipping tenant middleware for anonymous user")
            return None
        
        # Skip for superusers (they can access all tenants)
        if request.user.is_superuser:
            print("Skipping tenant middleware for superuser")
            request.tenant_id = None
            return None
        
        # Extract tenant_id from various sources
        tenant_id = self._extract_tenant_id(request)
        print(f"Extracted tenant_id: {tenant_id}")
        
        if tenant_id:
            # Validate tenant access
            if not self._validate_tenant_access(request.user, tenant_id):
                print(f"User {request.user.id} attempted to access tenant {tenant_id} without permission")
                return JsonResponse({'error': 'Access denied to tenant'}, status=403)
            
            request.tenant_id = tenant_id
            print(f"Set tenant context: {tenant_id} for user {request.user.id}")
        else:
            # Try to get default tenant for user
            default_tenant = self._get_default_tenant(request.user)
            if default_tenant:
                request.tenant_id = default_tenant
                print(f"Set default tenant context: {default_tenant} for user {request.user.id}")
            else:
                print(f"No tenant context found for user {request.user.id}")
                return JsonResponse({'error': 'No tenant context available'}, status=400)
        
        return None
    
    def _extract_tenant_id(self, request):
        """Extract tenant_id from request headers or user context."""
        # Priority order: Header > User context > Default
        
        # 1. Check X-Tenant-ID header (most common)
        tenant_header = request.META.get('HTTP_X_TENANT_ID')
        print(f"Tenant header: {tenant_header}")
        if tenant_header:
            try:
                tenant_id = uuid.UUID(tenant_header)
                print(f"Parsed tenant ID: {tenant_id}")
                return tenant_id
            except ValueError:
                print(f"Invalid tenant ID in header: {tenant_header}")
                logger.warning(f"Invalid tenant ID in header: {tenant_header}")
        
        # 2. Check user's current tenant context
        if hasattr(request.user, 'tenant_context') and request.user.tenant_context.current_tenant_id:
            print(f"User tenant context: {request.user.tenant_context.current_tenant_id}")
            return request.user.tenant_context.current_tenant_id
        
        # 3. Check if user has only one tenant (auto-select)
        user_tenants = self._get_user_tenants(request.user)
        print(f"User tenants: {user_tenants}")
        if len(user_tenants) == 1:
            print(f"Auto-selecting single tenant: {user_tenants[0]}")
            return user_tenants[0]
        
        print("No tenant ID found")
        return None
    
    def _validate_tenant_access(self, user, tenant_id):
        """Validate that user has access to the specified tenant."""
        try:
            from accounts.models import Membership
            return Membership.objects.filter(
                user=user,
                tenant_id=tenant_id,
                is_active=True
            ).exists()
        except ImportError:
            # Fallback if accounts app not yet available
            return True
    
    def _get_user_tenants(self, user):
        """Get list of tenant IDs that user has access to."""
        try:
            from accounts.models import Membership
            return list(Membership.objects.filter(
                user=user,
                is_active=True
            ).values_list('tenant_id', flat=True))
        except ImportError:
            return []
    
    def _get_default_tenant(self, user):
        """Get the default tenant for the user."""
        user_tenants = self._get_user_tenants(user)
        if user_tenants:
            return user_tenants[0]
        return None


class TenantDataIsolationMiddleware(MiddlewareMixin):
    """
    Middleware to enforce tenant data isolation at the database level.
    
    This middleware:
    1. Sets up database-level tenant filtering
    2. Ensures all queries are automatically filtered by tenant_id
    3. Prevents cross-tenant data access
    """
    
    def process_request(self, request):
        """Set up tenant isolation for the request."""
        if hasattr(request, 'tenant_id') and request.tenant_id:
            # Set tenant context in thread-local storage
            connection.tenant_id = request.tenant_id
            
            # Apply tenant filtering to all queries
            self._apply_tenant_filtering(request.tenant_id)
        
        return None
    
    def process_response(self, request, response):
        """Clean up tenant context after request."""
        if hasattr(connection, 'tenant_id'):
            delattr(connection, 'tenant_id')
        return response
    
    def _apply_tenant_filtering(self, tenant_id):
        """Apply tenant filtering to database queries."""
        # This would typically involve:
        # 1. Setting up database-level RLS policies
        # 2. Configuring query filters
        # 3. Ensuring all ORM queries include tenant_id filter
        
        # For now, we'll rely on the model managers to handle this
        # In a production system, you might use database-level RLS
        pass


class TenantPermissionMiddleware(MiddlewareMixin):
    """
    Middleware to enforce tenant-specific permissions.
    
    This middleware:
    1. Validates tenant-specific permissions
    2. Enforces role-based access control within tenant context
    3. Logs security violations
    """
    
    def process_request(self, request):
        """Validate tenant permissions for the request."""
        if hasattr(request, 'tenant_id') and request.tenant_id:
            # Check if user has required permissions for this tenant
            if not self._check_tenant_permissions(request):
                logger.warning(
                    f"Permission denied: User {request.user.id} "
                    f"accessing tenant {request.tenant_id} "
                    f"for {request.path}"
                )
                raise PermissionDenied("Insufficient permissions for this tenant")
        
        return None
    
    def _check_tenant_permissions(self, request):
        """Check if user has required permissions for the tenant."""
        try:
            from accounts.models import Membership
            
            # Get user's membership in the current tenant
            membership = Membership.objects.filter(
                user=request.user,
                tenant_id=request.tenant_id,
                is_active=True
            ).first()
            
            if not membership:
                return False
            
            # Check role-based permissions
            # This is a simplified version - in practice, you'd have more complex permission logic
            return membership.role in ['admin', 'user', 'viewer']
            
        except ImportError:
            # Fallback if accounts app not available
            return True


class AuditLoggingMiddleware(MiddlewareMixin):
    """
    Middleware to log all requests for audit purposes.
    
    This middleware:
    1. Logs all API requests with tenant context
    2. Records user actions for compliance
    3. Tracks data access patterns
    """
    
    def process_request(self, request):
        """Log the incoming request."""
        if not isinstance(request.user, AnonymousUser):
            logger.info(
                f"Request: {request.method} {request.path} "
                f"User: {request.user.id} "
                f"Tenant: {getattr(request, 'tenant_id', 'None')}"
            )
        return None
    
    def process_response(self, request, response):
        """Log the response."""
        if not isinstance(request.user, AnonymousUser):
            logger.info(
                f"Response: {response.status_code} "
                f"User: {request.user.id} "
                f"Tenant: {getattr(request, 'tenant_id', 'None')}"
            )
        return response
