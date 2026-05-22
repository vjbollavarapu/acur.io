"""
Audit Trail signals for automatic CRUD logging.

Automatically logs all create, update, and delete operations
for models that inherit from BaseTenantModel.
"""

import json
from django.db.models.signals import post_save, post_delete, pre_save
from django.dispatch import receiver
from django.conf import settings
from django.utils import timezone
from django.core.exceptions import ObjectDoesNotExist
import logging

from .models import AuditLog

logger = logging.getLogger(__name__)

# Store original values for comparison
_original_values = {}


@receiver(pre_save)
def audit_pre_save(sender, instance, **kwargs):
    """
    Store original values before save for change tracking.
    """
    # Only track models that inherit from BaseTenantModel
    if not hasattr(instance, 'tenant_id'):
        return
    
    # Skip AuditLog model to prevent recursion
    if sender == AuditLog:
        return
    
    # Skip if this is a new instance (no pk yet)
    if not instance.pk:
        return
    
    try:
        # Get the original instance from database
        original = sender.objects.get(pk=instance.pk)
        _original_values[instance.pk] = {
            'instance': original,
            'timestamp': timezone.now()
        }
    except ObjectDoesNotExist:
        # Instance was deleted, ignore
        pass


@receiver(post_save)
def audit_post_save(sender, instance, created, **kwargs):
    """
    Log CREATE and UPDATE operations.
    """
    # Only track models that inherit from BaseTenantModel
    if not hasattr(instance, 'tenant_id'):
        return
    
    # Skip AuditLog model to prevent recursion
    if sender == AuditLog:
        return
    
    try:
        # Get current user from thread-local storage or request
        actor = get_current_user()
        
        # Get additional context
        context = get_audit_context()
        
        if created:
            # Log CREATE operation
            AuditLog.log_create(
                instance=instance,
                actor=actor,
                ip_address=context.get('ip_address'),
                user_agent=context.get('user_agent')
            )
            logger.info(f"Audit: CREATE {sender._meta.label} (ID: {instance.pk})")
            
        else:
            # Log UPDATE operation
            changes = {}
            
            # Get original values if available
            if instance.pk in _original_values:
                original = _original_values[instance.pk]['instance']
                changes = get_field_changes(original, instance)
                
                # Clean up stored values
                del _original_values[instance.pk]
            
            if changes:
                AuditLog.log_update(
                    instance=instance,
                    actor=actor,
                    changes=changes,
                    ip_address=context.get('ip_address'),
                    user_agent=context.get('user_agent')
                )
                logger.info(f"Audit: UPDATE {sender._meta.label} (ID: {instance.pk}) - {len(changes)} fields changed")
            else:
                # No actual changes detected, skip logging
                logger.debug(f"Audit: UPDATE {sender._meta.label} (ID: {instance.pk}) - no changes detected")
                
    except Exception as e:
        logger.error(f"Audit logging failed for {sender._meta.label} (ID: {instance.pk}): {str(e)}")


@receiver(post_delete)
def audit_post_delete(sender, instance, **kwargs):
    """
    Log DELETE operations.
    """
    # Only track models that inherit from BaseTenantModel
    if not hasattr(instance, 'tenant_id'):
        return
    
    # Skip AuditLog model to prevent recursion
    if sender == AuditLog:
        return
    
    try:
        # Get current user from thread-local storage or request
        actor = get_current_user()
        
        # Get additional context
        context = get_audit_context()
        
        # Log DELETE operation
        AuditLog.log_delete(
            instance=instance,
            actor=actor,
            ip_address=context.get('ip_address'),
            user_agent=context.get('user_agent')
        )
        logger.info(f"Audit: DELETE {sender._meta.label} (ID: {instance.pk})")
        
    except Exception as e:
        logger.error(f"Audit logging failed for {sender._meta.label} (ID: {instance.pk}): {str(e)}")


def get_field_changes(old_instance, new_instance):
    """
    Compare two model instances and return field changes.
    
    Args:
        old_instance: Original instance
        new_instance: Updated instance
        
    Returns:
        dict: Dictionary of field changes {field_name: {'old': old_value, 'new': new_value}}
    """
    changes = {}
    
    # Get all fields from the model
    fields = new_instance._meta.fields
    
    for field in fields:
        field_name = field.name
        
        # Skip certain fields that change automatically
        if field_name in ['updated_at', 'last_updated', 'modified_at']:
            continue
            
        # Get values
        old_value = getattr(old_instance, field_name, None)
        new_value = getattr(new_instance, field_name, None)
        
        # Compare values
        if old_value != new_value:
            # Convert values to JSON-serializable format
            old_serialized = serialize_field_value(old_value)
            new_serialized = serialize_field_value(new_value)
            
            changes[field_name] = {
                'old': old_serialized,
                'new': new_serialized
            }
    
    return changes


def serialize_field_value(value):
    """
    Convert field value to JSON-serializable format.
    
    Args:
        value: Field value to serialize
        
    Returns:
        JSON-serializable value
    """
    if value is None:
        return None
    
    # Handle datetime objects
    if hasattr(value, 'isoformat'):
        return value.isoformat()
    
    # Handle UUID objects
    if hasattr(value, 'hex'):
        return str(value)
    
    # Handle model instances
    if hasattr(value, 'pk'):
        return {
            'model': f"{value._meta.app_label}.{value._meta.model_name}",
            'id': str(value.pk),
            'str': str(value)
        }
    
    # Handle lists/querysets
    if hasattr(value, '__iter__') and not isinstance(value, (str, bytes)):
        return [serialize_field_value(item) for item in value]
    
    # Handle dictionaries
    if isinstance(value, dict):
        return {k: serialize_field_value(v) for k, v in value.items()}
    
    # Return as-is for basic types
    return value


def get_current_user():
    """
    Get the current user from thread-local storage or request context.
    
    Returns:
        settings.AUTH_USER_MODEL instance or None
    """
    try:
        # Try to get from thread-local storage
        from threading import local
        _thread_locals = getattr(local(), 'audit_context', {})
        return _thread_locals.get('user')
    except:
        return None


def get_audit_context():
    """
    Get audit context (IP address, user agent, etc.).
    
    Returns:
        dict: Context information
    """
    try:
        # Try to get from thread-local storage
        from threading import local
        _thread_locals = getattr(local(), 'audit_context', {})
        return {
            'ip_address': _thread_locals.get('ip_address'),
            'user_agent': _thread_locals.get('user_agent')
        }
    except:
        return {}


def set_audit_context(user=None, ip_address=None, user_agent=None):
    """
    Set audit context for the current thread.
    
    Args:
        user: settings.AUTH_USER_MODEL instance
        ip_address: IP address string
        user_agent: settings.AUTH_USER_MODEL agent string
    """
    try:
        from threading import local
        _thread_locals = local()
        if not hasattr(_thread_locals, 'audit_context'):
            _thread_locals.audit_context = {}
        
        if user:
            _thread_locals.audit_context['user'] = user
        if ip_address:
            _thread_locals.audit_context['ip_address'] = ip_address
        if user_agent:
            _thread_locals.audit_context['user_agent'] = user_agent
    except:
        pass


def clear_audit_context():
    """
    Clear audit context for the current thread.
    """
    try:
        from threading import local
        _thread_locals = local()
        if hasattr(_thread_locals, 'audit_context'):
            del _thread_locals.audit_context
    except:
        pass
