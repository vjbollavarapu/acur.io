"""
Secure ViewSets for Monitoring System with Tenant Isolation
"""

from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.core.exceptions import PermissionDenied
from tenants.middleware import TenantContextMixin
from .models import (
    PerformanceMetric, SystemAlert, HealthCheck, ErrorLog, AuditLog
)
from .serializers import (
    PerformanceMetricSerializer, SystemAlertSerializer, HealthCheckSerializer,
    ErrorLogSerializer, AuditLogSerializer
)


class PerformanceMetricViewSet(TenantContextMixin, viewsets.ModelViewSet):
    """
    ViewSet for Performance Metrics with automatic tenant filtering
    """
    serializer_class = PerformanceMetricSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Automatically filtered by tenant context"""
        return PerformanceMetric.objects.all()
    
    def perform_create(self, serializer):
        """Set tenant on creation"""
        tenant = self.get_tenant()
        if not tenant:
            raise PermissionDenied("Tenant context required")
        
        serializer.save(tenant=tenant)
    
    @action(detail=False, methods=['get'])
    def dashboard_metrics(self, request):
        """Get dashboard metrics for current tenant"""
        tenant = self.get_tenant()
        if not tenant:
            raise PermissionDenied("Tenant context required")
        
        # Get recent metrics for dashboard
        metrics = self.get_queryset().filter(
            tenant=tenant,
            metric_type__in=['response_time', 'cpu_usage', 'memory_usage']
        ).order_by('-timestamp')[:10]
        
        serializer = self.get_serializer(metrics, many=True)
        return Response(serializer.data)


class SystemAlertViewSet(TenantContextMixin, viewsets.ModelViewSet):
    """
    ViewSet for System Alerts with automatic tenant filtering
    """
    serializer_class = SystemAlertSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Automatically filtered by tenant context"""
        return SystemAlert.objects.all()
    
    def perform_create(self, serializer):
        """Set tenant on creation"""
        tenant = self.get_tenant()
        if not tenant:
            raise PermissionDenied("Tenant context required")
        
        serializer.save(tenant=tenant)
    
    @action(detail=True, methods=['post'])
    def acknowledge_alert(self, request, pk=None):
        """Acknowledge a system alert"""
        alert = self.get_object()
        alert.status = 'acknowledged'
        alert.acknowledged_by = request.user
        alert.save(update_fields=['status', 'acknowledged_by'])
        return Response({'status': 'alert acknowledged'})
    
    @action(detail=True, methods=['post'])
    def resolve_alert(self, request, pk=None):
        """Resolve a system alert"""
        alert = self.get_object()
        alert.status = 'resolved'
        alert.resolved_by = request.user
        alert.save(update_fields=['status', 'resolved_by'])
        return Response({'status': 'alert resolved'})


class HealthCheckViewSet(TenantContextMixin, viewsets.ModelViewSet):
    """
    ViewSet for Health Checks with automatic tenant filtering
    """
    serializer_class = HealthCheckSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Automatically filtered by tenant context"""
        return HealthCheck.objects.all()
    
    def perform_create(self, serializer):
        """Set tenant on creation"""
        tenant = self.get_tenant()
        if not tenant:
            raise PermissionDenied("Tenant context required")
        
        serializer.save(tenant=tenant)
    
    @action(detail=False, methods=['get'])
    def current_status(self, request):
        """Get current health status for tenant"""
        tenant = self.get_tenant()
        if not tenant:
            raise PermissionDenied("Tenant context required")
        
        # Get latest health check
        latest_check = self.get_queryset().filter(
            tenant=tenant
        ).order_by('-timestamp').first()
        
        if latest_check:
            serializer = self.get_serializer(latest_check)
            return Response(serializer.data)
        else:
            return Response({'status': 'no_health_checks'}, status=status.HTTP_404_NOT_FOUND)


class ErrorLogViewSet(TenantContextMixin, viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for Error Logs with automatic tenant filtering (Read-only)
    """
    serializer_class = ErrorLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Automatically filtered by tenant context"""
        return ErrorLog.objects.all()
    
    @action(detail=False, methods=['get'])
    def recent_errors(self, request):
        """Get recent errors for tenant"""
        tenant = self.get_tenant()
        if not tenant:
            raise PermissionDenied("Tenant context required")
        
        # Get recent errors
        errors = self.get_queryset().filter(
            tenant=tenant
        ).order_by('-timestamp')[:20]
        
        serializer = self.get_serializer(errors, many=True)
        return Response(serializer.data)


class AuditLogViewSet(TenantContextMixin, viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for Audit Logs with automatic tenant filtering (Read-only)
    """
    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Automatically filtered by tenant context"""
        return AuditLog.objects.all()
    
    @action(detail=False, methods=['get'])
    def user_activities(self, request):
        """Get user activities for tenant"""
        tenant = self.get_tenant()
        if not tenant:
            raise PermissionDenied("Tenant context required")
        
        # Get user activities
        activities = self.get_queryset().filter(
            tenant=tenant,
            user=request.user
        ).order_by('-timestamp')[:50]
        
        serializer = self.get_serializer(activities, many=True)
        return Response(serializer.data)
