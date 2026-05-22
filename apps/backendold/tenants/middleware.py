from django.http import Http404
from django.utils.deprecation import MiddlewareMixin
from django.core.exceptions import PermissionDenied
from .models import Tenant
import threading
import logging

logger = logging.getLogger('tenancy.audit')

# Thread-local storage for tenant context
_thread_locals = threading.local()


def get_current_tenant():
    """Get the current tenant from thread-local storage"""
    return getattr(_thread_locals, 'tenant', None)


def set_current_tenant(tenant):
    """Set the current tenant in thread-local storage"""
    _thread_locals.tenant = tenant


class TenantMiddleware(MiddlewareMixin):
    """
    Middleware to extract tenant context from headers or subdomain
    """
    
    def process_request(self, request):
        tenant = None
        
        # Skip for unauthenticated users
        if not hasattr(request, 'user') or not request.user.is_authenticated:
            request.tenant = None
            request.membership = None
            return None
        
        # Method 1: Extract from X-Tenant-ID header (highest priority)
        tenant_id = request.META.get('HTTP_X_TENANT_ID')
        if tenant_id:
            tenant = self._get_tenant_from_header(tenant_id, request.user)
            # If tenant_id was provided but validation failed, don't fall back to other methods
            if not tenant:
                request.tenant = None
                request.membership = None
                return None
        
        # Method 2: Extract from subdomain mapping
        if not tenant:
            host = request.get_host()
            subdomain = self._extract_subdomain(host)
            if subdomain:
                tenant = self._get_tenant_by_subdomain(subdomain, request.user)
        
        # Method 3: Extract from user's primary tenant (only if no explicit tenant_id provided)
        if not tenant and not tenant_id:
            tenant = self._get_user_primary_tenant(request.user)
        
        # Method 4: Extract from user's first active tenant (only if no explicit tenant_id provided)
        if not tenant and not tenant_id:
            tenant = self._get_user_first_tenant(request.user)
        
        # Set tenant and membership in request
        if tenant:
            membership = self._get_user_membership(request.user, tenant)
            if membership and membership.is_active:
                request.tenant = tenant
                request.membership = membership
                request.tenant_roles = self._get_user_roles(membership)
                request.tenant_permissions = self._get_user_permissions(membership)
            else:
                # User doesn't have valid membership
                request.tenant = None
                request.membership = None
        else:
            request.tenant = None
            request.membership = None
        
        # Set tenant in thread-local storage
        set_current_tenant(request.tenant)
        
        return None
    
    def process_response(self, request, response):
        # Clean up thread-local storage
        set_current_tenant(None)
        return response
    
    def _extract_subdomain(self, host):
        """Extract subdomain from host"""
        # Remove port if present
        if ':' in host:
            host = host.split(':')[0]
        
        # Split by dots
        parts = host.split('.')
        
        # For localhost development
        if 'localhost' in host or '127.0.0.1' in host:
            if len(parts) > 1:
                return parts[0]
            return None
        
        # For production domains (e.g., tenant.example.com)
        if len(parts) >= 3:
            return parts[0]
        
        return None
    
    def _get_tenant_from_header(self, tenant_id, user):
        """Get tenant from header with membership validation"""
        try:
            tenant = Tenant.objects.get(id=tenant_id, status='active')
            # CRITICAL: Validate user has active membership
            if user.tenant_memberships.filter(tenant=tenant, is_active=True).exists():
                return tenant
        except Tenant.DoesNotExist:
            pass
        return None
    
    def _get_tenant_by_subdomain(self, subdomain, user):
        """Get tenant by subdomain mapping with membership validation"""
        try:
            tenant = Tenant.objects.get(
                name__iexact=subdomain,
                status='active'
            )
            # CRITICAL: Validate user has active membership
            if user.tenant_memberships.filter(tenant=tenant, is_active=True).exists():
                return tenant
        except Tenant.DoesNotExist:
            pass
        return None
    
    def _get_user_primary_tenant(self, user):
        """Get user's primary tenant"""
        try:
            membership = user.tenant_memberships.filter(
                is_active=True,
                role__in=['superadmin', 'partneradmin', 'firmadmin']
            ).first()
            return membership.tenant if membership else None
        except:
            return None
    
    def _get_user_first_tenant(self, user):
        """Get user's first active tenant"""
        try:
            membership = user.tenant_memberships.filter(is_active=True).first()
            return membership.tenant if membership else None
        except:
            return None
    
    def _get_user_membership(self, user, tenant):
        """Get user's membership in tenant"""
        try:
            return user.tenant_memberships.get(tenant=tenant, is_active=True)
        except:
            return None
    
    def _get_user_roles(self, membership):
        """Get user's roles in tenant"""
        return [membership.role] if membership else []
    
    def _get_user_permissions(self, membership):
        """Get user's permissions in tenant"""
        # This can be expanded based on role-based permissions
        role_permissions = {
            'superadmin': ['*'],
            'partneradmin': ['view', 'create', 'update', 'delete'],
            'firmadmin': ['view', 'create', 'update'],
            'clientuser': ['view']
        }
        return role_permissions.get(membership.role, []) if membership else []


class TenantPermissionMiddleware(MiddlewareMixin):
    """
    Middleware to enforce tenant access for protected routes
    """
    
    TENANT_PROTECTED_PATHS = [
        '/api/tenant/',
        '/api/admin/',
    ]
    
    def process_request(self, request):
        path = request.path_info
        
        # Check if path requires tenant context
        if any(path.startswith(p) for p in self.TENANT_PROTECTED_PATHS):
            if not request.user.is_authenticated:
                raise PermissionDenied("Authentication required for tenant-protected routes")
            
            if not hasattr(request, 'tenant') or not request.tenant:
                raise PermissionDenied("Tenant context required for this route")
            
            if not hasattr(request, 'membership') or not request.membership:
                raise PermissionDenied("Valid tenant membership required")
            
            # Log tenant access for audit
            logger.info(
                f"Tenant access granted: user={request.user.id} "
                f"tenant={request.tenant.id} path={path} "
                f"role={request.membership.role}"
            )


class TenantContextMixin:
    """
    Mixin to add tenant context to views with automatic filtering
    """
    
    def get_tenant(self):
        """Get the current tenant from request"""
        return getattr(self.request, 'tenant', None)
    
    def get_membership(self):
        """Get the current membership from request"""
        return getattr(self.request, 'membership', None)
    
    def get_queryset(self):
        """Override to filter by tenant - CRITICAL SECURITY"""
        queryset = super().get_queryset()
        tenant = self.get_tenant()
        
        # CRITICAL: No tenant context = return empty queryset
        if not tenant:
            return queryset.none()
        
        # Filter by tenant if model has tenant field
        if hasattr(queryset.model, 'tenant'):
            return queryset.filter(tenant=tenant)
        elif hasattr(queryset.model, 'tenant_id'):
            return queryset.filter(tenant_id=tenant.id)
        
        # If no tenant field, return empty queryset for safety
        return queryset.none()
    
    def perform_create(self, serializer):
        """Override to stamp tenant on creation - CRITICAL SECURITY"""
        tenant = self.get_tenant()
        
        if not tenant:
            raise PermissionDenied("Tenant context required for creation")
        
        # Stamp tenant_id on creation
        if hasattr(serializer.Meta.model, 'tenant'):
            serializer.save(tenant=tenant)
        elif hasattr(serializer.Meta.model, 'tenant_id'):
            serializer.save(tenant_id=tenant.id)
        else:
            # If no tenant field, raise error
            raise PermissionDenied("Model does not support tenant isolation")
    
    def perform_update(self, serializer):
        """Override to track who updated the record"""
        serializer.save(updated_by=self.request.user)
    
    def check_tenant_permission(self, required_permission=None):
        """Check if user has permission for current tenant"""
        membership = self.get_membership()
        
        if not membership:
            return False
        
        if required_permission:
            return required_permission in getattr(self.request, 'tenant_permissions', [])
        
        return True


class TenantPermissionMixin:
    """
    Mixin to add tenant-based permissions
    """
    
    def check_tenant_permission(self, tenant, required_roles=None):
        """Check if user has permission for the tenant"""
        if not self.request.user.is_authenticated:
            return False
        
        user = self.request.user
        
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
    
    def get_accessible_tenants(self):
        """Get tenants that the user can access"""
        user = self.request.user
        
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
