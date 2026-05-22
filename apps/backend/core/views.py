"""
Core API views with tenant filtering.

Provides base views and utilities for multi-tenant API endpoints.
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from core.models import SystemConfiguration
from core.serializers import SystemConfigurationSerializer


class TenantFilteredViewSet(viewsets.ModelViewSet):
    """
    Base ViewSet that automatically filters by tenant_id.
    
    All viewsets inheriting from this will automatically:
    1. Filter queryset by tenant_id from request context
    2. Set tenant_id when creating new objects
    3. Ensure tenant isolation
    """
    
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    
    def get_queryset(self):
        """Filter queryset by tenant_id."""
        queryset = super().get_queryset()
        
        # Get tenant_id from request
        tenant_id = getattr(self.request, 'tenant_id', None)
        if tenant_id and hasattr(queryset.model, 'tenant_id'):
            return queryset.filter(tenant_id=tenant_id)
        
        return queryset
    
    def perform_create(self, serializer):
        """Set tenant_id when creating new objects."""
        # Try to get tenant_id from request (set by middleware)
        tenant_id = getattr(self.request, 'tenant_id', None)
        
        # If not set by middleware, try to extract from header
        if not tenant_id:
            tenant_header = self.request.META.get('HTTP_X_TENANT_ID')
            if tenant_header:
                try:
                    import uuid
                    tenant_id = uuid.UUID(tenant_header)
                except ValueError:
                    pass
        
        # If still not found, try to get from user's membership
        if not tenant_id:
            from accounts.models import Membership
            membership = Membership.objects.filter(
                user=self.request.user,
                is_active=True
            ).first()
            if membership:
                tenant_id = membership.tenant_id
        
        if tenant_id:
            serializer.save(tenant_id=tenant_id, created_by=self.request.user)
        else:
            raise ValueError("No tenant_id found in request")
    
    def perform_update(self, serializer):
        """Set updated_by when updating objects."""
        serializer.save(updated_by=self.request.user)
    
    def perform_destroy(self, instance):
        """Soft delete instead of hard delete."""
        if hasattr(instance, 'soft_delete'):
            instance.soft_delete(user=self.request.user)
        else:
            super().perform_destroy(instance)


class SystemConfigurationViewSet(TenantFilteredViewSet):
    """
    ViewSet for system configuration management.
    """
    
    queryset = SystemConfiguration.objects.all()
    serializer_class = SystemConfigurationSerializer
    search_fields = ['key', 'description']
    filterset_fields = ['is_active']
    ordering_fields = ['key', 'created_at']
    ordering = ['key']
    
    @action(detail=False, methods=['get'])
    def active(self, request):
        """Get only active configurations."""
        queryset = self.get_queryset().filter(is_active=True)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def toggle_active(self, request, pk=None):
        """Toggle the active status of a configuration."""
        config = self.get_object()
        config.is_active = not config.is_active
        config.save(update_fields=['is_active'])
        serializer = self.get_serializer(config)
        return Response(serializer.data)