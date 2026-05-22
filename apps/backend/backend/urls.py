"""
URL configuration for backend project.

Multi-tenant Django REST Framework project with Row-Based Multi-Tenancy (RLS).
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # API Documentation (Swagger UI)
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    
    # API v1 endpoints
    path('api/v1/', include([
        path('core/', include('core.urls')),
        path('accounts/', include('accounts.urls')),
        path('reconciliation/', include('reconciliation.urls')),
        path('compliance/', include('compliance.urls')),
        path('advisory/', include('advisory.urls')),
        path('audit-trail/', include('audit_trail.urls')),
        path('credit-control/', include('creditcontrol.urls')),
        path('decisionlog/', include('decisionlog.urls')),
        path('notifications/', include('notifications.urls')),
        path('ai-ops/', include('ai_ops.urls')),
        path('finance/', include('finance.urls')),
        path('analytics/', include('analytics.urls')),
    ])),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
