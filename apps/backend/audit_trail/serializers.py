"""
Audit Trail serializers for the acurio_backend project.

Provides serialization for audit log models.
"""

from rest_framework import serializers
from .models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    """
    Serializer for AuditLog model.
    
    Provides read-only access to audit log entries with tenant filtering.
    """
    
    actor_name = serializers.CharField(source='actor.get_full_name', read_only=True)
    actor_email = serializers.EmailField(source='actor.email', read_only=True)
    
    class Meta:
        model = AuditLog
        fields = [
            'id', 'tenant_id', 'action', 'model_name', 'record_id',
            'changes', 'actor', 'actor_name', 'actor_email',
            'ip_address', 'user_agent', 'timestamp'
        ]
        read_only_fields = [
            'id', 'tenant_id', 'action', 'model_name', 'record_id',
            'changes', 'actor', 'ip_address', 'user_agent', 'timestamp'
        ]
    
    def to_representation(self, instance):
        """Custom representation to include computed fields."""
        data = super().to_representation(instance)
        
        # Add computed fields
        data['time_ago'] = self._get_time_ago(instance.created_at)
        data['action_display'] = self._get_action_display(instance.action)
        data['status_display'] = self._get_status_display(instance.status)
        
        return data
    
    def _get_time_ago(self, created_at):
        """Get human-readable time ago string."""
        from django.utils import timezone
        from datetime import timedelta
        
        now = timezone.now()
        diff = now - created_at
        
        if diff.days > 0:
            return f"{diff.days} day{'s' if diff.days > 1 else ''} ago"
        elif diff.seconds > 3600:
            hours = diff.seconds // 3600
            return f"{hours} hour{'s' if hours > 1 else ''} ago"
        elif diff.seconds > 60:
            minutes = diff.seconds // 60
            return f"{minutes} minute{'s' if minutes > 1 else ''} ago"
        else:
            return "Just now"
    
    def _get_action_display(self, action):
        """Get human-readable action display."""
        action_map = {
            'CREATE': 'Created',
            'READ': 'Viewed',
            'UPDATE': 'Updated',
            'DELETE': 'Deleted',
            'LOGIN': 'Logged In',
            'LOGOUT': 'Logged Out',
            'EXPORT': 'Exported',
            'IMPORT': 'Imported',
            'DOWNLOAD': 'Downloaded',
            'UPLOAD': 'Uploaded',
            'AI_PROCESS': 'AI Processed',
            'RECONCILE': 'Reconciled',
            'CLASSIFY': 'Classified',
            'FORECAST': 'Forecasted',
            'ANOMALY_DETECT': 'Anomaly Detected',
        }
        return action_map.get(action, action.title())
    
    def _get_status_display(self, status):
        """Get human-readable status display."""
        status_map = {
            'SUCCESS': 'Success',
            'FAILURE': 'Failed',
            'PENDING': 'Pending',
            'IN_PROGRESS': 'In Progress',
            'CANCELLED': 'Cancelled',
        }
        return status_map.get(status, status.title())


class AuditLogCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating audit log entries.
    
    Used internally by the system to create audit log entries.
    """
    
    class Meta:
        model = AuditLog
        fields = [
            'user_id', 'user_email', 'action', 'resource_type', 
            'resource_id', 'description', 'status', 'ip_address', 
            'user_agent', 'metadata'
        ]
    
    def create(self, validated_data):
        """Create audit log entry with tenant context."""
        # Add tenant_id from request context
        request = self.context.get('request')
        if request and hasattr(request, 'tenant_id'):
            validated_data['tenant_id'] = request.tenant_id
        
        return super().create(validated_data)


class AuditLogSummarySerializer(serializers.Serializer):
    """
    Serializer for audit log summary statistics.
    """
    
    total_logs = serializers.IntegerField()
    unique_actions = serializers.IntegerField()
    resource_types = serializers.IntegerField()
    recent_activity = serializers.IntegerField()
    last_updated = serializers.DateTimeField(allow_null=True)


class AuditLogUserStatsSerializer(serializers.Serializer):
    """
    Serializer for user-based audit log statistics.
    """
    
    user_email = serializers.EmailField()
    user_id = serializers.UUIDField()
    total_actions = serializers.IntegerField()
    last_action = serializers.DateTimeField()


class AuditLogActionStatsSerializer(serializers.Serializer):
    """
    Serializer for action-based audit log statistics.
    """
    
    action = serializers.CharField()
    count = serializers.IntegerField()
    last_occurrence = serializers.DateTimeField()
