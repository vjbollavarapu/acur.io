from django.db import models
from django.contrib.auth import get_user_model
from .middleware import get_current_tenant
import uuid

User = get_user_model()


class TenantAwareModel(models.Model):
    """
    Abstract base model that automatically adds tenant isolation
    """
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
    """
    Manager that automatically filters by current tenant
    """
    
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


class TenantAwareModelWithManager(TenantAwareModel):
    """
    Abstract model with tenant-aware manager
    """
    objects = TenantAwareManager()
    
    class Meta:
        abstract = True


class UUIDTenantAwareModel(TenantAwareModelWithManager):
    """
    Abstract model with UUID primary key and tenant isolation
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        abstract = True


class TenantOwnedModel(UUIDTenantAwareModel):
    """
    Abstract model owned by a tenant with creator tracking
    """
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_%(class)s_set')
    
    class Meta:
        abstract = True
    
    def save(self, *args, **kwargs):
        # Automatically set created_by if not already set
        if not self.created_by_id:
            from django.contrib.auth import get_user
            try:
                self.created_by = get_user()
            except:
                pass
        super().save(*args, **kwargs)


def get_user():
    """Get current user from request context"""
    from django.contrib.auth import get_user_model
    from django.contrib.auth.models import AnonymousUser
    
    # Try to get user from thread-local storage or request
    # This is a simplified implementation - you might need to adjust based on your setup
    try:
        from django.contrib.auth import get_user
        return get_user()
    except:
        return AnonymousUser()
