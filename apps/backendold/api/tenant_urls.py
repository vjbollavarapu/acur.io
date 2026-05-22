"""
Tenant API URL Configuration

This module defines URL patterns for tenant-specific APIs that require
authentication and tenant context.
"""

from django.urls import path, include
from . import tenant_views
from .routers import TenantSpectacularAPIView, TenantSpectacularSwaggerView, TenantSpectacularRedocView

# Tenant API URL patterns
urlpatterns = [
    # Tenant API endpoints
    path('dashboard/', tenant_views.tenant_dashboard, name='tenant-dashboard'),
    path('reconciliation/', tenant_views.reconciliation_summary, name='tenant-reconciliation'),
    path('compliance/', tenant_views.compliance_status, name='tenant-compliance'),
    path('reporting/', tenant_views.reporting_analytics, name='tenant-reporting'),
    
    # Tenant API documentation
    path('schema/', TenantSpectacularAPIView.as_view(), name='tenant-schema'),
    path('docs/', TenantSpectacularSwaggerView.as_view(url_name='tenant-schema'), name='tenant-swagger-ui'),
    path('redoc/', TenantSpectacularRedocView.as_view(url_name='tenant-schema'), name='tenant-redoc'),
    
    # Include tenant-specific app URLs
    path('tenants/', include('tenants.urls')),
    path('users/', include('users.urls')),
    path('reconciliation/', include('reconciliation.urls')),
    path('compliance/', include('compliance.urls')),
    path('reporting/', include('reporting.urls')),
    path('integrations/', include('integrations.urls')),
    path('billing/', include('billing.urls')),
    path('support/', include('support.urls')),
    path('monitoring/', include('monitoring.urls')),
    path('help/', include('help.urls')),
    path('pilot/', include('pilot.urls')),
]
