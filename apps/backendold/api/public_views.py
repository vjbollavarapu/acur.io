"""
Public API Views for Acurio Platform

These views handle public endpoints that don't require authentication
or tenant context, such as user registration, login, pricing, etc.
"""

from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample
from drf_spectacular.types import OpenApiTypes


@extend_schema(
    summary="Health Check",
    description="Check if the API is running and healthy",
    tags=["Public API"],
    responses={
        200: {
            "description": "API is healthy",
            "examples": {
                "application/json": {
                    "status": "healthy",
                    "message": "Acurio API is running",
                    "version": "1.0.0"
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([AllowAny])
def health_check(request):
    """Public health check endpoint"""
    return Response({
        'status': 'healthy',
        'message': 'Acurio API is running',
        'version': '1.0.0'
    }, status=status.HTTP_200_OK)


@extend_schema(
    summary="API Information",
    description="Get general information about the API",
    tags=["Public API"],
    responses={
        200: {
            "description": "API information",
            "examples": {
                "application/json": {
                    "name": "Acurio API",
                    "description": "AI-powered reconciliation and compliance platform",
                    "version": "1.0.0",
                    "features": [
                        "Multi-tenant architecture",
                        "AI-powered reconciliation",
                        "Tax compliance workflows",
                        "Real-time reporting"
                    ]
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([AllowAny])
def api_info(request):
    """Get API information"""
    return Response({
        'name': 'Acurio API',
        'description': 'AI-powered reconciliation and compliance platform',
        'version': '1.0.0',
        'features': [
            'Multi-tenant architecture',
            'AI-powered reconciliation',
            'Tax compliance workflows',
            'Real-time reporting',
            'Bank and ERP integrations',
            'Role-based access control'
        ],
        'endpoints': {
            'public': '/api/public/',
            'tenant': '/api/tenant/',
            'docs': {
                'public': '/api/public/docs/',
                'tenant': '/api/tenant/docs/'
            }
        }
    }, status=status.HTTP_200_OK)


@extend_schema(
    summary="Pricing Information",
    description="Get current pricing plans and features",
    tags=["Public API"],
    responses={
        200: {
            "description": "Pricing information",
            "examples": {
                "application/json": {
                    "plans": [
                        {
                            "name": "Basic",
                            "price": 99,
                            "currency": "USD",
                            "period": "month",
                            "features": [
                                "Up to 5 users",
                                "Basic reconciliation",
                                "Standard support"
                            ]
                        }
                    ]
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([AllowAny])
def pricing_info(request):
    """Get pricing information"""
    return Response({
        'plans': [
            {
                'name': 'Basic',
                'price': 99,
                'currency': 'USD',
                'period': 'month',
                'features': [
                    'Up to 5 users',
                    'Basic reconciliation',
                    'Standard support',
                    '1GB data storage'
                ],
                'popular': False
            },
            {
                'name': 'Professional',
                'price': 299,
                'currency': 'USD',
                'period': 'month',
                'features': [
                    'Up to 25 users',
                    'Advanced reconciliation',
                    'Priority support',
                    '10GB data storage',
                    'Custom integrations'
                ],
                'popular': True
            },
            {
                'name': 'Enterprise',
                'price': 999,
                'currency': 'USD',
                'period': 'month',
                'features': [
                    'Unlimited users',
                    'AI-powered reconciliation',
                    '24/7 support',
                    'Unlimited data storage',
                    'Custom integrations',
                    'Dedicated account manager'
                ],
                'popular': False
            }
        ],
        'trial': {
            'duration_days': 14,
            'features': 'All Professional features',
            'no_credit_card_required': True
        }
    }, status=status.HTTP_200_OK)


@extend_schema(
    summary="Tenant Onboarding Information",
    description="Get information about tenant onboarding process",
    tags=["Public API"],
    responses={
        200: {
            "description": "Onboarding information",
            "examples": {
                "application/json": {
                    "steps": [
                        {
                            "step": 1,
                            "title": "Create Account",
                            "description": "Sign up with your email"
                        }
                    ]
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([AllowAny])
def onboarding_info(request):
    """Get tenant onboarding information"""
    return Response({
        'steps': [
            {
                'step': 1,
                'title': 'Create Account',
                'description': 'Sign up with your email address and create a secure password',
                'estimated_time': '2 minutes'
            },
            {
                'step': 2,
                'title': 'Verify Email',
                'description': 'Check your email and click the verification link',
                'estimated_time': '1 minute'
            },
            {
                'step': 3,
                'title': 'Complete Profile',
                'description': 'Add your company information and preferences',
                'estimated_time': '5 minutes'
            },
            {
                'step': 4,
                'title': 'Choose Plan',
                'description': 'Select the plan that best fits your needs',
                'estimated_time': '3 minutes'
            },
            {
                'step': 5,
                'title': 'Setup Integration',
                'description': 'Connect your bank accounts and ERP systems',
                'estimated_time': '10 minutes'
            }
        ],
        'total_estimated_time': '21 minutes',
        'support_available': True,
        'support_contact': 'support@acurio.com'
    }, status=status.HTTP_200_OK)
