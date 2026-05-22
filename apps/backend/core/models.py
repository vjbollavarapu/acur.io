"""
Core models for the prjdjango project.

Provides base models with tenant isolation and audit logging.
"""

import uuid
from django.db import models
from django.conf import settings
from django.utils import timezone


class BaseTenantModel(models.Model):
    """
    Base model for all tenant-scoped models.
    
    Provides:
    - tenant_id field for row-level security
    - Audit fields (created_at, updated_at, created_by, updated_by)
    - Soft delete functionality
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant_id = models.UUIDField(db_index=True, help_text="Tenant identifier for row-level security")
    
    # Audit fields
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True, db_index=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='%(class)s_created',
        help_text="settings.AUTH_USER_MODEL who created this record"
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='%(class)s_updated',
        help_text="settings.AUTH_USER_MODEL who last updated this record"
    )
    
    # Soft delete
    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    deleted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='%(class)s_deleted',
        help_text="settings.AUTH_USER_MODEL who deleted this record"
    )
    
    class Meta:
        abstract = True
        indexes = [
            models.Index(fields=['tenant_id', 'created_at']),
            models.Index(fields=['tenant_id', 'is_deleted']),
        ]
    
    def soft_delete(self, user=None):
        """Soft delete the record."""
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.deleted_by = user
        self.save(update_fields=['is_deleted', 'deleted_at', 'deleted_by'])
    
    def restore(self, user=None):
        """Restore a soft-deleted record."""
        self.is_deleted = False
        self.deleted_at = None
        self.deleted_by = None
        self.updated_by = user
        self.save(update_fields=['is_deleted', 'deleted_at', 'deleted_by', 'updated_by'])


class BaseModel(models.Model):
    """
    Base model for non-tenant models.
    
    Provides audit fields without tenant isolation.
    """
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Audit fields
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True, db_index=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='%(class)s_created',
        help_text="settings.AUTH_USER_MODEL who created this record"
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='%(class)s_updated',
        help_text="settings.AUTH_USER_MODEL who last updated this record"
    )
    
    class Meta:
        abstract = True


class TenantContext(models.Model):
    """
    Stores the current tenant context for a user session.
    """
    
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tenant_context')
    current_tenant_id = models.UUIDField(null=True, blank=True, help_text="Currently active tenant")
    last_tenant_switch = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'tenant_context'
    
    def __str__(self):
        return f"Tenant context for {self.user.username}"


class SystemConfiguration(BaseModel):
    """
    System-wide configuration settings.
    """
    
    key = models.CharField(max_length=255, unique=True, db_index=True)
    value = models.JSONField()
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'system_configuration'
        verbose_name = 'System Configuration'
        verbose_name_plural = 'System Configurations'
    
    def __str__(self):
        return f"{self.key}: {self.value}"
