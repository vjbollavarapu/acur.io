"""
Audit Trail models for immutable logging of all CRUD events.

Provides comprehensive audit logging for regulatory compliance and data tracking.
"""

import uuid
import json
from django.db import models
from django.conf import settings
from django.utils import timezone
from core.models import BaseModel, BaseTenantModel


class AuditLog(BaseTenantModel):
    """
    Audit log for tracking all CRUD operations.
    
    Automatically logs create, read, update, and delete operations
    for all models in the system.
    """
    
    # Core audit fields
    action = models.CharField(
        max_length=20,
        choices=[
            ('CREATE', 'Create'),
            ('READ', 'Read'),
            ('UPDATE', 'Update'),
            ('DELETE', 'Delete'),
        ],
        db_index=True,
        help_text="CRUD action performed"
    )
    
    model_name = models.CharField(
        max_length=100,
        db_index=True,
        help_text="Name of the model that was affected"
    )
    
    record_id = models.UUIDField(
        null=True,
        blank=True,
        db_index=True,
        help_text="ID of the affected record"
    )
    
    changes = models.JSONField(
        default=dict,
        blank=True,
        help_text="JSON object containing field changes (old -> new values)"
    )
    
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='audit_actions',
        help_text="settings.AUTH_USER_MODEL who performed the action"
    )
    
    # Additional context
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        help_text="IP address of the actor"
    )
    
    user_agent = models.TextField(
        blank=True,
        null=True,
        help_text="settings.AUTH_USER_MODEL agent string"
    )
    
    # Timestamps
    timestamp = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
        help_text="When the action occurred"
    )
    
    class Meta:
        db_table = 'audit_trail_auditlog'
        verbose_name = 'Audit Log'
        verbose_name_plural = 'Audit Logs'
        indexes = [
            models.Index(fields=['tenant_id', 'timestamp']),
            models.Index(fields=['tenant_id', 'action']),
            models.Index(fields=['tenant_id', 'model_name']),
            models.Index(fields=['actor', 'timestamp']),
            models.Index(fields=['record_id']),
        ]
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.action} {self.model_name} (ID: {self.record_id}) at {self.timestamp}"
    
    @classmethod
    def log_crud_action(cls, action, instance, actor=None, changes=None, **kwargs):
        """
        Log a CRUD action for a model instance.
        
        Args:
            action: CRUD action ('CREATE', 'UPDATE', 'DELETE')
            instance: Model instance
            actor: settings.AUTH_USER_MODEL who performed the action
            changes: Dictionary of field changes (for UPDATE)
            **kwargs: Additional context (ip_address, user_agent, etc.)
        """
        # Get tenant_id from instance if it has one
        tenant_id = getattr(instance, 'tenant_id', None)
        
        # Get record ID
        record_id = getattr(instance, 'id', None)
        
        # Get model name
        model_name = f"{instance._meta.app_label}.{instance._meta.model_name}"
        
        return cls.objects.create(
            tenant_id=tenant_id,
            action=action,
            model_name=model_name,
            record_id=record_id,
            changes=changes or {},
            actor=actor,
            **kwargs
        )
    
    @classmethod
    def log_create(cls, instance, actor=None, **kwargs):
        """Log a CREATE action."""
        return cls.log_crud_action('CREATE', instance, actor, **kwargs)
    
    @classmethod
    def log_update(cls, instance, actor=None, changes=None, **kwargs):
        """Log an UPDATE action."""
        return cls.log_crud_action('UPDATE', instance, actor, changes, **kwargs)
    
    @classmethod
    def log_delete(cls, instance, actor=None, **kwargs):
        """Log a DELETE action."""
        return cls.log_crud_action('DELETE', instance, actor, **kwargs)


class ComplianceEvent(BaseModel):
    """
    Specific compliance events for regulatory reporting.
    """
    
    tenant_id = models.UUIDField(db_index=True)
    
    # Event details
    event_type = models.CharField(max_length=100, db_index=True)
    event_category = models.CharField(max_length=50, db_index=True)
    severity = models.CharField(max_length=20, choices=[
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ], default='medium')
    
    # Regulatory information
    regulatory_framework = models.CharField(max_length=100)
    regulation_section = models.CharField(max_length=100, blank=True)
    compliance_status = models.CharField(max_length=50, choices=[
        ('compliant', 'Compliant'),
        ('non_compliant', 'Non-Compliant'),
        ('under_review', 'Under Review'),
    ])
    
    # Event data
    event_data = models.JSONField(default=dict)
    affected_records = models.JSONField(default=list)
    
    # Resolution
    is_resolved = models.BooleanField(default=False)
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='resolved_compliance_events'
    )
    resolution_notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'audit_trail_complianceevent'
        verbose_name = 'Compliance Event'
        verbose_name_plural = 'Compliance Events'
        indexes = [
            models.Index(fields=['tenant_id', 'event_type']),
            models.Index(fields=['tenant_id', 'severity']),
            models.Index(fields=['regulatory_framework', 'compliance_status']),
        ]
    
    def __str__(self):
        return f"{self.event_type} - {self.severity} ({self.regulatory_framework})"


class SecurityEvent(BaseModel):
    """
    Security-related events for monitoring and alerting.
    """
    
    tenant_id = models.UUIDField(db_index=True)
    
    # Event details
    event_type = models.CharField(max_length=100, db_index=True)
    severity = models.CharField(max_length=20, choices=[
        ('info', 'Information'),
        ('warning', 'Warning'),
        ('error', 'Error'),
        ('critical', 'Critical'),
    ], default='info')
    
    # Security context
    threat_type = models.CharField(max_length=100, blank=True)
    attack_vector = models.CharField(max_length=100, blank=True)
    source_ip = models.GenericIPAddressField(null=True, blank=True)
    target_resource = models.CharField(max_length=255, blank=True)
    
    # Event data
    event_data = models.JSONField(default=dict)
    indicators = models.JSONField(default=list, help_text="Security indicators")
    
    # Response
    is_incident = models.BooleanField(default=False)
    incident_id = models.UUIDField(null=True, blank=True)
    response_actions = models.JSONField(default=list)
    
    class Meta:
        db_table = 'audit_trail_securityevent'
        verbose_name = 'Security Event'
        verbose_name_plural = 'Security Events'
        indexes = [
            models.Index(fields=['tenant_id', 'event_type']),
            models.Index(fields=['tenant_id', 'severity']),
            models.Index(fields=['is_incident']),
        ]
    
    def __str__(self):
        return f"{self.event_type} - {self.severity}"
