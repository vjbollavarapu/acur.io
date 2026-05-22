"""
Serializers for Monitoring System
"""

from rest_framework import serializers
from .models import (
    PerformanceMetric, SystemAlert, HealthCheck, ErrorLog, AuditLog
)


class PerformanceMetricSerializer(serializers.ModelSerializer):
    """Serializer for Performance Metrics"""
    
    class Meta:
        model = PerformanceMetric
        fields = [
            'id', 'metric_name', 'metric_type', 'value', 'unit',
            'timestamp', 'tenant', 'created_at'
        ]
        read_only_fields = ['id', 'tenant', 'created_at']


class SystemAlertSerializer(serializers.ModelSerializer):
    """Serializer for System Alerts"""
    
    class Meta:
        model = SystemAlert
        fields = [
            'id', 'alert_type', 'severity', 'title', 'description',
            'status', 'acknowledged_by', 'resolved_by', 'created_at',
            'updated_at', 'tenant'
        ]
        read_only_fields = [
            'id', 'acknowledged_by', 'resolved_by', 'created_at',
            'updated_at', 'tenant'
        ]


class HealthCheckSerializer(serializers.ModelSerializer):
    """Serializer for Health Checks"""
    
    class Meta:
        model = HealthCheck
        fields = [
            'id', 'service_name', 'status', 'response_time',
            'error_message', 'timestamp', 'tenant', 'created_at'
        ]
        read_only_fields = ['id', 'tenant', 'created_at']


class ErrorLogSerializer(serializers.ModelSerializer):
    """Serializer for Error Logs"""
    
    class Meta:
        model = ErrorLog
        fields = [
            'id', 'error_type', 'error_message', 'stack_trace',
            'user_id', 'request_path', 'timestamp', 'tenant', 'created_at'
        ]
        read_only_fields = ['id', 'tenant', 'created_at']


class AuditLogSerializer(serializers.ModelSerializer):
    """Serializer for Audit Logs"""
    
    class Meta:
        model = AuditLog
        fields = [
            'id', 'action', 'resource_type', 'resource_id',
            'user_id', 'ip_address', 'user_agent', 'timestamp',
            'tenant', 'created_at'
        ]
        read_only_fields = ['id', 'tenant', 'created_at']
