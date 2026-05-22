"""
Simple API Documentation

This module provides a minimal working API documentation endpoint.
"""

from django.urls import path
from rest_framework.permissions import AllowAny
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.http import JsonResponse


@api_view(['GET'])
@permission_classes([AllowAny])
def simple_schema(request):
    """Simple API schema endpoint"""
    schema = {
        "openapi": "3.0.2",
        "info": {
            "title": "Acurio API",
            "description": "AI-powered reconciliation and compliance platform",
            "version": "1.0.0"
        },
        "paths": {
            "/api/health/": {
                "get": {
                    "summary": "Health Check",
                    "responses": {
                        "200": {
                            "description": "API is healthy"
                        }
                    }
                }
            }
        }
    }
    
    return JsonResponse(schema)


@api_view(['GET'])
@permission_classes([AllowAny])
def simple_swagger(request):
    """Simple Swagger UI"""
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Acurio API Documentation</title>
        <link rel="stylesheet" type="text/css" href="https://unpkg.com/swagger-ui-dist@4.15.5/swagger-ui.css" />
    </head>
    <body>
        <div id="swagger-ui"></div>
        <script src="https://unpkg.com/swagger-ui-dist@4.15.5/swagger-ui-bundle.js"></script>
        <script>
            SwaggerUIBundle({
                url: '/api/simple/schema/',
                dom_id: '#swagger-ui'
            });
        </script>
    </body>
    </html>
    """
    return Response(html, content_type='text/html')


urlpatterns = [
    path('schema/', simple_schema, name='simple-schema'),
    path('swagger/', simple_swagger, name='simple-swagger'),
]
