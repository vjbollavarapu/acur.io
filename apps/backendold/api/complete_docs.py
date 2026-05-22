"""
COMPLETE API Documentation - ALL Endpoints

This provides comprehensive API documentation with ALL available endpoints.
"""

from django.urls import path
from rest_framework.permissions import AllowAny
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.http import JsonResponse


@api_view(['GET'])
@permission_classes([AllowAny])
def all_endpoints_schema(request):
    """Returns complete OpenAPI schema with ALL endpoints"""
    schema = {
        "openapi": "3.0.2",
        "info": {
            "title": "Acurio API - Complete Documentation",
            "description": "AI-powered reconciliation and compliance platform with ALL endpoints documented",
            "version": "1.0.0",
            "contact": {
                "name": "Acurio Support",
                "email": "support@acurio.com"
            }
        },
        "servers": [
            {
                "url": "http://127.0.0.1:8000/api",
                "description": "Development server"
            }
        ],
        "paths": {
            # Public API Endpoints (No Authentication Required)
            "/api/public/health/": {
                "get": {
                    "summary": "Public Health Check",
                    "description": "Check if the API is running (no authentication required)",
                    "tags": ["Public", "Health"],
                    "responses": {
                        "200": {
                            "description": "API is healthy",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "status": {"type": "string", "example": "healthy"},
                                            "message": {"type": "string", "example": "API is running"},
                                            "version": {"type": "string", "example": "1.0.0"}
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "/api/public/info/": {
                "get": {
                    "summary": "API Information",
                    "description": "Get basic API information",
                    "tags": ["Public"],
                    "responses": {
                        "200": {
                            "description": "API information",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "name": {"type": "string", "example": "Acurio API"},
                                            "version": {"type": "string", "example": "1.0.0"},
                                            "description": {"type": "string", "example": "AI-powered reconciliation and compliance platform"}
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "/api/public/auth/login/": {
                "post": {
                    "summary": "User Login",
                    "description": "Authenticate user and get JWT tokens",
                    "tags": ["Authentication", "Public"],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "email": {"type": "string", "example": "user@example.com"},
                                        "password": {"type": "string", "example": "password123"}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Login successful",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "access": {"type": "string", "example": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."},
                                            "refresh": {"type": "string", "example": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."}
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "/api/public/auth/register/": {
                "post": {
                    "summary": "User Registration",
                    "description": "Register a new user account",
                    "tags": ["Authentication", "Public"],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "email": {"type": "string", "example": "user@example.com"},
                                        "password": {"type": "string", "example": "password123"},
                                        "first_name": {"type": "string", "example": "John"},
                                        "last_name": {"type": "string", "example": "Doe"}
                                    }
                                }
                            }
                        }
                    },
                    "responses": {
                        "201": {
                            "description": "User created successfully"
                        }
                    }
                }
            },

            # Public Tenant Endpoints (No Authentication Required)
            "/api/public-tenant/help/articles/": {
                "get": {
                    "summary": "List Help Articles",
                    "description": "Get list of help articles (no authentication required)",
                    "tags": ["Help", "Public"],
                    "responses": {
                        "200": {
                            "description": "List of help articles",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "array",
                                        "items": {
                                            "type": "object",
                                            "properties": {
                                                "id": {"type": "integer"},
                                                "title": {"type": "string"},
                                                "slug": {"type": "string"},
                                                "summary": {"type": "string"},
                                                "category": {"type": "string"}
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "/api/public-tenant/help/languages/": {
                "get": {
                    "summary": "Supported Languages",
                    "description": "Get list of supported languages",
                    "tags": ["Help", "Public"],
                    "responses": {
                        "200": {
                            "description": "List of supported languages",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "array",
                                        "items": {
                                            "type": "object",
                                            "properties": {
                                                "code": {"type": "string", "example": "en"},
                                                "name": {"type": "string", "example": "English"},
                                                "native_name": {"type": "string", "example": "English"}
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "/api/public-tenant/status/health/": {
                "get": {
                    "summary": "Public System Health",
                    "description": "Get system health status",
                    "tags": ["Status", "Public"],
                    "responses": {
                        "200": {
                            "description": "System health status",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "status": {"type": "string", "example": "healthy"},
                                            "timestamp": {"type": "string", "example": "2024-12-23T14:05:40Z"},
                                            "version": {"type": "string", "example": "1.0.0"}
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },

            # Tenant API Endpoints (JWT Authentication Required)
            "/api/tenant/dashboard/": {
                "get": {
                    "summary": "Tenant Dashboard",
                    "description": "Get tenant dashboard data (requires JWT authentication and tenant context)",
                    "tags": ["Tenant", "Dashboard"],
                    "security": [{"BearerAuth": []}],
                    "responses": {
                        "200": {
                            "description": "Dashboard data",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "tenant_name": {"type": "string"},
                                            "user_count": {"type": "integer"},
                                            "reconciliation_count": {"type": "integer"},
                                            "compliance_status": {"type": "string"}
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "/api/tenant/reconciliation/jobs/": {
                "get": {
                    "summary": "List Reconciliation Jobs",
                    "description": "Get list of reconciliation jobs for the tenant",
                    "tags": ["Tenant", "Reconciliation"],
                    "security": [{"BearerAuth": []}],
                    "responses": {
                        "200": {
                            "description": "List of reconciliation jobs",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "array",
                                        "items": {
                                            "type": "object",
                                            "properties": {
                                                "id": {"type": "integer"},
                                                "name": {"type": "string"},
                                                "status": {"type": "string"},
                                                "created_at": {"type": "string"}
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "/api/tenant/compliance/checks/": {
                "get": {
                    "summary": "Compliance Checks",
                    "description": "Get compliance check results for the tenant",
                    "tags": ["Tenant", "Compliance"],
                    "security": [{"BearerAuth": []}],
                    "responses": {
                        "200": {
                            "description": "Compliance check results",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "array",
                                        "items": {
                                            "type": "object",
                                            "properties": {
                                                "id": {"type": "integer"},
                                                "check_type": {"type": "string"},
                                                "status": {"type": "string"},
                                                "last_run": {"type": "string"}
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "/api/tenant/help/articles/": {
                "get": {
                    "summary": "Tenant Help Articles",
                    "description": "Get help articles for the tenant",
                    "tags": ["Tenant", "Help"],
                    "security": [{"BearerAuth": []}],
                    "responses": {
                        "200": {
                            "description": "Help articles for the tenant",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "array",
                                        "items": {
                                            "type": "object",
                                            "properties": {
                                                "id": {"type": "integer"},
                                                "title": {"type": "string"},
                                                "content": {"type": "string"},
                                                "category": {"type": "string"}
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "/api/tenant/monitoring/metrics/": {
                "get": {
                    "summary": "System Metrics",
                    "description": "Get system metrics for the tenant",
                    "tags": ["Tenant", "Monitoring"],
                    "security": [{"BearerAuth": []}],
                    "responses": {
                        "200": {
                            "description": "System metrics",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "cpu_usage": {"type": "number"},
                                            "memory_usage": {"type": "number"},
                                            "disk_usage": {"type": "number"},
                                            "api_calls": {"type": "integer"}
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "/api/tenant/support/tickets/": {
                "get": {
                    "summary": "Support Tickets",
                    "description": "Get support tickets for the tenant",
                    "tags": ["Tenant", "Support"],
                    "security": [{"BearerAuth": []}],
                    "responses": {
                        "200": {
                            "description": "Support tickets",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "array",
                                        "items": {
                                            "type": "object",
                                            "properties": {
                                                "id": {"type": "integer"},
                                                "title": {"type": "string"},
                                                "status": {"type": "string"},
                                                "priority": {"type": "string"},
                                                "created_at": {"type": "string"}
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },

            # Admin API Endpoints (SuperAdmin Required)
            "/api/admin/tenants/": {
                "get": {
                    "summary": "List All Tenants",
                    "description": "Get list of all tenants (SuperAdmin only)",
                    "tags": ["Admin", "Tenants"],
                    "security": [{"BearerAuth": []}],
                    "responses": {
                        "200": {
                            "description": "List of all tenants",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "array",
                                        "items": {
                                            "type": "object",
                                            "properties": {
                                                "id": {"type": "integer"},
                                                "name": {"type": "string"},
                                                "status": {"type": "string"},
                                                "user_count": {"type": "integer"},
                                                "created_at": {"type": "string"}
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "/api/admin/analytics/": {
                "get": {
                    "summary": "System Analytics",
                    "description": "Get system-wide analytics (SuperAdmin only)",
                    "tags": ["Admin", "Analytics"],
                    "security": [{"BearerAuth": []}],
                    "responses": {
                        "200": {
                            "description": "System analytics",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "total_tenants": {"type": "integer"},
                                            "total_users": {"type": "integer"},
                                            "total_reconciliations": {"type": "integer"},
                                            "system_health": {"type": "string"}
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        },
        "components": {
            "securitySchemes": {
                "BearerAuth": {
                    "type": "http",
                    "scheme": "bearer",
                    "bearerFormat": "JWT",
                    "description": "JWT token for authentication. Include in Authorization header: 'Bearer <token>'"
                }
            },
            "schemas": {
                "Error": {
                    "type": "object",
                    "properties": {
                        "detail": {"type": "string", "example": "Error message"},
                        "code": {"type": "string", "example": "error_code"}
                    }
                },
                "AuthTokens": {
                    "type": "object",
                    "properties": {
                        "access": {"type": "string", "description": "JWT access token"},
                        "refresh": {"type": "string", "description": "JWT refresh token"}
                    }
                }
            }
        },
        "tags": [
            {
                "name": "Public",
                "description": "Public endpoints that don't require authentication"
            },
            {
                "name": "Authentication",
                "description": "User authentication and authorization"
            },
            {
                "name": "Health",
                "description": "Health check endpoints"
            },
            {
                "name": "Help",
                "description": "Help system and documentation"
            },
            {
                "name": "Status",
                "description": "System status and monitoring"
            },
            {
                "name": "Tenant",
                "description": "Tenant-specific endpoints (requires JWT authentication and tenant context)"
            },
            {
                "name": "Dashboard",
                "description": "Dashboard and analytics"
            },
            {
                "name": "Reconciliation",
                "description": "AI-powered reconciliation features"
            },
            {
                "name": "Compliance",
                "description": "Compliance checking and reporting"
            },
            {
                "name": "Monitoring",
                "description": "System monitoring and metrics"
            },
            {
                "name": "Support",
                "description": "Customer support and ticketing"
            },
            {
                "name": "Admin",
                "description": "Administrative endpoints (SuperAdmin access required)"
            },
            {
                "name": "Analytics",
                "description": "Analytics and reporting"
            }
        ]
    }
    
    return JsonResponse(schema)


@api_view(['GET'])
@permission_classes([AllowAny])
def complete_swagger_ui(request):
    """Returns working Swagger UI HTML"""
    html_content = '''<!DOCTYPE html>
<html>
<head>
    <title>Acurio API - Complete Documentation</title>
    <link rel="stylesheet" type="text/css" href="https://unpkg.com/swagger-ui-dist@4.15.5/swagger-ui.css" />
    <style>
        html { box-sizing: border-box; overflow: -moz-scrollbars-vertical; overflow-y: scroll; }
        *, *:before, *:after { box-sizing: inherit; }
        body { margin:0; background: #fafafa; }
        .swagger-ui .topbar { display: none; }
    </style>
</head>
<body>
    <div id="swagger-ui"></div>
    <script src="https://unpkg.com/swagger-ui-dist@4.15.5/swagger-ui-bundle.js"></script>
    <script src="https://unpkg.com/swagger-ui-dist@4.15.5/swagger-ui-standalone-preset.js"></script>
    <script>
        window.onload = function() {
            SwaggerUIBundle({
                url: '/api/complete/schema/',
                dom_id: '#swagger-ui',
                deepLinking: true,
                presets: [
                    SwaggerUIBundle.presets.apis,
                    SwaggerUIStandalonePreset
                ],
                plugins: [
                    SwaggerUIBundle.plugins.DownloadUrl
                ],
                layout: "StandaloneLayout",
                tryItOutEnabled: true,
                supportedSubmitMethods: ['get', 'post', 'put', 'delete', 'patch'],
                onComplete: function() {
                    console.log('Complete Swagger UI loaded successfully');
                }
            });
        };
    </script>
</body>
</html>'''
    
    return Response(html_content, content_type='text/html')


urlpatterns = [
    path('schema/', all_endpoints_schema, name='all-endpoints-schema'),
    path('swagger/', complete_swagger_ui, name='complete-swagger-ui'),
    path('', complete_swagger_ui, name='complete-swagger-ui-root'),
]
