from django.db import models
from django.contrib.auth import get_user_model
from tenants.models import Tenant

User = get_user_model()


class SystemMetric(models.Model):
    """
    System performance metrics
    """
    METRIC_TYPES = [
        ('cpu', 'CPU Usage'),
        ('memory', 'Memory Usage'),
        ('disk', 'Disk Usage'),
        ('network', 'Network I/O'),
        ('database', 'Database Performance'),
        ('redis', 'Redis Performance'),
        ('celery', 'Celery Queue'),
        ('api', 'API Performance'),
    ]
    
    metric_type = models.CharField(max_length=20, choices=METRIC_TYPES)
    name = models.CharField(max_length=100)
    value = models.FloatField()
    unit = models.CharField(max_length=20, default='')
    
    # Context
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    instance = models.CharField(max_length=100, default='default')
    
    # Metadata
    timestamp = models.DateTimeField(auto_now_add=True)
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'monitoring_system_metrics'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['metric_type', 'timestamp']),
            models.Index(fields=['tenant', 'timestamp']),
        ]


class Alert(models.Model):
    """
    System alerts and notifications
    """
    SEVERITY_CHOICES = [
        ('info', 'Info'),
        ('warning', 'Warning'),
        ('error', 'Error'),
        ('critical', 'Critical'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('acknowledged', 'Acknowledged'),
        ('resolved', 'Resolved'),
        ('suppressed', 'Suppressed'),
    ]
    
    name = models.CharField(max_length=200)
    description = models.TextField()
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    
    # Context
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    source = models.CharField(max_length=100, default='system')
    
    # Resolution
    acknowledged_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'monitoring_alerts'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['severity', 'status']),
            models.Index(fields=['tenant', 'created_at']),
        ]


class HealthCheck(models.Model):
    """
    System health checks
    """
    STATUS_CHOICES = [
        ('healthy', 'Healthy'),
        ('degraded', 'Degraded'),
        ('unhealthy', 'Unhealthy'),
    ]
    
    service_name = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    response_time = models.FloatField(help_text="Response time in milliseconds")
    error_message = models.TextField(blank=True)
    
    # Context
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    instance = models.CharField(max_length=100, default='default')
    
    # Metadata
    checked_at = models.DateTimeField(auto_now_add=True)
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'monitoring_health_checks'
        ordering = ['-checked_at']
        indexes = [
            models.Index(fields=['service_name', 'status']),
            models.Index(fields=['tenant', 'checked_at']),
        ]


class PerformanceMetric(models.Model):
    """
    Application performance metrics
    """
    METRIC_TYPES = [
        ('api_response_time', 'API Response Time'),
        ('database_query_time', 'Database Query Time'),
        ('reconciliation_time', 'Reconciliation Time'),
        ('compliance_check_time', 'Compliance Check Time'),
        ('ai_processing_time', 'AI Processing Time'),
        ('file_upload_time', 'File Upload Time'),
        ('export_time', 'Export Time'),
    ]
    
    metric_type = models.CharField(max_length=50, choices=METRIC_TYPES)
    endpoint = models.CharField(max_length=200, blank=True)
    method = models.CharField(max_length=10, blank=True)
    response_time = models.FloatField(help_text="Response time in milliseconds")
    status_code = models.IntegerField(null=True, blank=True)
    
    # Context
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Metadata
    timestamp = models.DateTimeField(auto_now_add=True)
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'monitoring_performance_metrics'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['metric_type', 'timestamp']),
            models.Index(fields=['tenant', 'timestamp']),
        ]


class BusinessMetric(models.Model):
    """
    Business metrics and KPIs
    """
    METRIC_TYPES = [
        ('active_users', 'Active Users'),
        ('revenue', 'Revenue'),
        ('subscriptions', 'Subscriptions'),
        ('reconciliations', 'Reconciliations'),
        ('compliance_checks', 'Compliance Checks'),
        ('ai_usage', 'AI Usage'),
        ('api_calls', 'API Calls'),
        ('storage_usage', 'Storage Usage'),
    ]
    
    metric_type = models.CharField(max_length=50, choices=METRIC_TYPES)
    value = models.FloatField()
    unit = models.CharField(max_length=20, default='')
    
    # Context
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    period = models.CharField(max_length=20, default='daily')  # daily, weekly, monthly
    
    # Metadata
    timestamp = models.DateTimeField(auto_now_add=True)
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'monitoring_business_metrics'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['metric_type', 'timestamp']),
            models.Index(fields=['tenant', 'timestamp']),
        ]
