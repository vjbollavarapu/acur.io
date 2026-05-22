"""
URL configuration for backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Public API endpoints (no authentication required)
    path('api/public/', include('api.public_urls')),
    
    # Public tenant endpoints (no authentication required for public info)
    path('api/public-tenant/', include('api.public_tenant_urls')),
    
    # Tenant API endpoints (authentication and tenant context required)
    path('api/tenant/', include('api.tenant_urls')),
    
    # Admin API endpoints (admin access required)
    path('api/admin/', include('admin_management.urls')),
    
    # Unified API documentation
    path('api/docs/', include('api.docs_urls')),
    
    # Simple API documentation (working version)
    path('api/simple/', include('api.simple_docs')),
    
    # Complete API documentation (ALL endpoints)
    path('api/complete/', include('api.complete_docs')),
    
    # Legacy API endpoints (for backward compatibility)
    path('api/', include('api.urls')),
]
