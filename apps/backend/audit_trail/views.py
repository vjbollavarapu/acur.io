"""
Audit Trail views for the acurio_backend project.

Provides API endpoints for audit trail management with tenant filtering.
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters
from django.db import models

from core.views import TenantFilteredViewSet
from .models import AuditLog
from .serializers import AuditLogSerializer


class AuditLogViewSet(TenantFilteredViewSet):
    """
    ViewSet for audit log management with tenant filtering.
    
    Automatically filters by tenant_id and provides read-only access to audit logs.
    """
    
    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['action', 'model_name', 'actor__username', 'actor__email']
    filterset_fields = ['action', 'model_name', 'actor']
    ordering_fields = ['timestamp', 'action', 'model_name']
    ordering = ['-timestamp']
    
    def get_queryset(self):
        """Filter audit logs by tenant and user permissions."""
        queryset = super().get_queryset()
        
        # Additional filtering based on user role
        if hasattr(self.request.user, 'role'):
            if self.request.user.role in ['SuperAdmin', 'PartnerAdmin']:
                # Super admins and partner admins can see all logs
                pass
            elif self.request.user.role == 'FirmAdmin':
                # Firm admins can see logs for their firm
                queryset = queryset.filter(tenant_id=self.request.tenant_id)
            else:
                # Regular users can only see their own logs
                queryset = queryset.filter(
                    tenant_id=self.request.tenant_id,
                    user_id=self.request.user.id
                )
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get audit log summary statistics."""
        queryset = self.get_queryset()
        
        # Calculate summary statistics
        total_logs = queryset.count()
        action_counts = queryset.values('action').distinct().count()
        resource_types = queryset.values('resource_type').distinct().count()
        
        # Recent activity (last 24 hours)
        from django.utils import timezone
        from datetime import timedelta
        recent_logs = queryset.filter(
            created_at__gte=timezone.now() - timedelta(days=1)
        ).count()
        
        return Response({
            'total_logs': total_logs,
            'unique_actions': action_counts,
            'resource_types': resource_types,
            'recent_activity': recent_logs,
            'last_updated': queryset.first().created_at if queryset.exists() else None
        })
    
    @action(detail=False, methods=['get'])
    def by_user(self, request):
        """Get audit logs grouped by user."""
        queryset = self.get_queryset()
        
        # Group by user and get counts
        user_stats = queryset.values('user_email', 'user_id').annotate(
            total_actions=models.Count('id'),
            last_action=models.Max('created_at')
        ).order_by('-total_actions')
        
        return Response(user_stats)
    
    @action(detail=False, methods=['get'])
    def by_action(self, request):
        """Get audit logs grouped by action type."""
        queryset = self.get_queryset()
        
        # Group by action and get counts
        action_stats = queryset.values('action').annotate(
            count=models.Count('id'),
            last_occurrence=models.Max('created_at')
        ).order_by('-count')
        
        return Response(action_stats)
    
    @action(detail=False, methods=['get'])
    def export(self, request):
        """Export audit logs to CSV format."""
        queryset = self.get_queryset()
        
        # Apply any additional filters from query parameters
        if 'start_date' in request.query_params:
            queryset = queryset.filter(created_at__gte=request.query_params['start_date'])
        if 'end_date' in request.query_params:
            queryset = queryset.filter(created_at__lte=request.query_params['end_date'])
        
        # Limit to last 1000 records for export
        queryset = queryset[:1000]
        
        # Convert to CSV format
        import csv
        from django.http import HttpResponse
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="audit_logs.csv"'
        
        writer = csv.writer(response)
        writer.writerow([
            'Timestamp', 'User', 'Action', 'Resource Type', 'Resource ID', 
            'Status', 'Description', 'IP Address', 'User Agent'
        ])
        
        for log in queryset:
            writer.writerow([
                log.created_at.isoformat(),
                log.user_email,
                log.action,
                log.resource_type,
                log.resource_id,
                log.status,
                log.description,
                log.ip_address,
                log.user_agent
            ])
        
        return response
