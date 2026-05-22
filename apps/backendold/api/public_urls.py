"""
Public API URL Configuration

This module defines URL patterns for public APIs that don't require
authentication or tenant context.
"""

from django.urls import path, include
from . import public_views
from .routers import PublicSpectacularAPIView, PublicSpectacularSwaggerView, PublicSpectacularRedocView

# Public API URL patterns
urlpatterns = [
    # Public API endpoints
    path('health/', public_views.health_check, name='public-health'),
    path('info/', public_views.api_info, name='public-info'),
    path('pricing/', public_views.pricing_info, name='public-pricing'),
    path('onboarding/', public_views.onboarding_info, name='public-onboarding'),
    
    # Public API documentation
    path('schema/', PublicSpectacularAPIView.as_view(), name='public-schema'),
    path('docs/', PublicSpectacularSwaggerView.as_view(url_name='public-schema'), name='public-swagger-ui'),
    path('redoc/', PublicSpectacularRedocView.as_view(url_name='public-schema'), name='public-redoc'),
    
    # Include authentication URLs (public endpoints)
    path('auth/', include('users.urls')),
    
    # Include waitlist URLs (public endpoints)
    path('waitlist/', include('waitlist.urls')),
]
