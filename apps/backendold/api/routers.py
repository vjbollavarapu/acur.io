"""
API Routers for Acurio Platform

This module defines separate routers for public and tenant-specific APIs
to provide better organization and security boundaries.
"""

from rest_framework.routers import DefaultRouter
from drf_spectacular.utils import extend_schema_view, extend_schema
from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView


class PublicRouter(DefaultRouter):
    """
    Router for public APIs that don't require authentication or tenant context.
    
    Includes:
    - User registration and authentication
    - Public pricing information
    - Tenant onboarding
    - Public documentation
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.trailing_slash = False


class TenantRouter(DefaultRouter):
    """
    Router for tenant-specific APIs that require authentication and tenant context.
    
    Includes:
    - Reconciliation operations
    - Compliance workflows
    - Reporting and analytics
    - Tenant management
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.trailing_slash = False


# Create router instances
public_router = PublicRouter()
tenant_router = TenantRouter()


# Public API Views
@extend_schema_view(
    get=extend_schema(
        summary="Public API Schema",
        description="OpenAPI schema for public APIs (no authentication required)",
        tags=["Public API"]
    )
)
class PublicSpectacularAPIView(SpectacularAPIView):
    """Public API schema endpoint"""
    schema_generator = None
    permission_classes = []  # No authentication required
    
    def get_schema(self, request, public):
        """Generate schema for public APIs only"""
        generator = self.schema_generator_class(
            urlconf=self.urlconf,
            patterns=self.get_patterns(),
            api_version=self.api_version,
            title="Acurio Public API",
            description="Public APIs for Acurio platform - no authentication required",
            version=self.api_version,
        )
        return generator.get_schema(request=request, public=public)


@extend_schema_view(
    get=extend_schema(
        summary="Public API Documentation",
        description="Swagger UI for public APIs",
        tags=["Public API"]
    )
)
class PublicSpectacularSwaggerView(SpectacularSwaggerView):
    """Public API Swagger UI"""
    permission_classes = []  # No authentication required
    url_name = 'public-schema'


@extend_schema_view(
    get=extend_schema(
        summary="Public API ReDoc",
        description="ReDoc documentation for public APIs",
        tags=["Public API"]
    )
)
class PublicSpectacularRedocView(SpectacularRedocView):
    """Public API ReDoc"""
    permission_classes = []  # No authentication required
    url_name = 'public-schema'


# Tenant API Views
@extend_schema_view(
    get=extend_schema(
        summary="Tenant API Schema",
        description="OpenAPI schema for tenant APIs (JWT + tenant context required)",
        tags=["Tenant API"]
    )
)
class TenantSpectacularAPIView(SpectacularAPIView):
    """Tenant API schema endpoint"""
    schema_generator = None
    
    def get_schema(self, request, public):
        """Generate schema for tenant APIs only"""
        generator = self.schema_generator_class(
            urlconf=self.urlconf,
            patterns=self.get_patterns(),
            api_version=self.api_version,
            title="Acurio Tenant API",
            description="Tenant-specific APIs for Acurio platform - JWT authentication and tenant context required",
            version=self.api_version,
        )
        return generator.get_schema(request=request, public=public)


@extend_schema_view(
    get=extend_schema(
        summary="Tenant API Documentation",
        description="Swagger UI for tenant APIs",
        tags=["Tenant API"]
    )
)
class TenantSpectacularSwaggerView(SpectacularSwaggerView):
    """Tenant API Swagger UI"""
    url_name = 'tenant-schema'


@extend_schema_view(
    get=extend_schema(
        summary="Tenant API ReDoc",
        description="ReDoc documentation for tenant APIs",
        tags=["Tenant API"]
    )
)
class TenantSpectacularRedocView(SpectacularRedocView):
    """Tenant API ReDoc"""
    url_name = 'tenant-schema'
