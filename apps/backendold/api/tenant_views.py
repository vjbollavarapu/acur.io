"""
Tenant API Views for Acurio Platform

These views handle tenant-specific endpoints that require authentication
and tenant context, such as reconciliation, compliance, reporting, etc.
"""

from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample
from drf_spectacular.types import OpenApiTypes
from tenants.middleware import get_current_tenant


@extend_schema(
    summary="Tenant Dashboard",
    description="Get tenant dashboard data and statistics",
    tags=["Tenant API"],
    responses={
        200: {
            "description": "Dashboard data",
            "examples": {
                "application/json": {
                    "tenant": {
                        "name": "Example Corp",
                        "type": "firm",
                        "status": "active"
                    },
                    "stats": {
                        "total_reconciliations": 150,
                        "pending_reconciliations": 5,
                        "compliance_score": 95
                    }
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def tenant_dashboard(request):
    """Get tenant dashboard data"""
    tenant = get_current_tenant()
    
    if not tenant:
        return Response({
            'error': 'No tenant context found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    return Response({
        'tenant': {
            'id': str(tenant.id),
            'name': tenant.name,
            'type': tenant.type,
            'status': tenant.status,
            'subscription_plan': tenant.subscription_plan
        },
        'stats': {
            'total_reconciliations': 150,  # TODO: Get from actual data
            'pending_reconciliations': 5,
            'compliance_score': 95,
            'active_users': tenant.users.count(),
            'data_volume_used': 0,  # TODO: Calculate from actual data
            'data_volume_limit': tenant.max_data_volume
        },
        'recent_activity': [
            {
                'type': 'reconciliation',
                'description': 'Bank reconciliation completed',
                'timestamp': '2024-01-15T10:30:00Z'
            },
            {
                'type': 'compliance',
                'description': 'Tax report generated',
                'timestamp': '2024-01-15T09:15:00Z'
            }
        ]
    }, status=status.HTTP_200_OK)


@extend_schema(
    summary="Reconciliation Summary",
    description="Get reconciliation summary for the tenant",
    tags=["Tenant API"],
    parameters=[
        OpenApiParameter(
            name='period',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            description='Time period for reconciliation data',
            examples=[
                OpenApiExample('Last 7 days', value='7d'),
                OpenApiExample('Last 30 days', value='30d'),
                OpenApiExample('Last 90 days', value='90d'),
            ]
        )
    ],
    responses={
        200: {
            "description": "Reconciliation summary",
            "examples": {
                "application/json": {
                    "period": "30d",
                    "total_transactions": 1250,
                    "matched_transactions": 1200,
                    "unmatched_transactions": 50,
                    "match_rate": 96.0
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def reconciliation_summary(request):
    """Get reconciliation summary"""
    tenant = get_current_tenant()
    period = request.query_params.get('period', '30d')
    
    if not tenant:
        return Response({
            'error': 'No tenant context found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # TODO: Get actual reconciliation data
    return Response({
        'period': period,
        'total_transactions': 1250,
        'matched_transactions': 1200,
        'unmatched_transactions': 50,
        'match_rate': 96.0,
        'ai_suggestions': 15,
        'manual_reviews': 8,
        'last_updated': '2024-01-15T10:30:00Z'
    }, status=status.HTTP_200_OK)


@extend_schema(
    summary="Compliance Status",
    description="Get compliance status and requirements for the tenant",
    tags=["Tenant API"],
    responses={
        200: {
            "description": "Compliance status",
            "examples": {
                "application/json": {
                    "overall_score": 95,
                    "requirements": [
                        {
                            "name": "Tax Filing",
                            "status": "compliant",
                            "due_date": "2024-04-15",
                            "score": 100
                        }
                    ]
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def compliance_status(request):
    """Get compliance status"""
    tenant = get_current_tenant()
    
    if not tenant:
        return Response({
            'error': 'No tenant context found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # TODO: Get actual compliance data
    return Response({
        'overall_score': 95,
        'requirements': [
            {
                'name': 'Tax Filing',
                'status': 'compliant',
                'due_date': '2024-04-15',
                'score': 100,
                'last_updated': '2024-01-15T10:30:00Z'
            },
            {
                'name': 'Financial Reporting',
                'status': 'in_progress',
                'due_date': '2024-01-31',
                'score': 85,
                'last_updated': '2024-01-15T09:15:00Z'
            },
            {
                'name': 'Audit Trail',
                'status': 'compliant',
                'due_date': '2024-12-31',
                'score': 100,
                'last_updated': '2024-01-15T08:00:00Z'
            }
        ],
        'upcoming_deadlines': [
            {
                'requirement': 'Financial Reporting',
                'due_date': '2024-01-31',
                'days_remaining': 16
            }
        ]
    }, status=status.HTTP_200_OK)


@extend_schema(
    summary="Reporting Analytics",
    description="Get reporting analytics and insights for the tenant",
    tags=["Tenant API"],
    parameters=[
        OpenApiParameter(
            name='report_type',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            description='Type of report to generate',
            examples=[
                OpenApiExample('Financial Summary', value='financial'),
                OpenApiExample('Reconciliation Report', value='reconciliation'),
                OpenApiExample('Compliance Report', value='compliance'),
            ]
        ),
        OpenApiParameter(
            name='date_range',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            description='Date range for the report',
            examples=[
                OpenApiExample('Last month', value='last_month'),
                OpenApiExample('Last quarter', value='last_quarter'),
                OpenApiExample('Last year', value='last_year'),
            ]
        )
    ],
    responses={
        200: {
            "description": "Report data",
            "examples": {
                "application/json": {
                    "report_type": "financial",
                    "date_range": "last_month",
                    "data": {
                        "total_revenue": 125000,
                        "total_expenses": 85000,
                        "net_income": 40000
                    }
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def reporting_analytics(request):
    """Get reporting analytics"""
    tenant = get_current_tenant()
    report_type = request.query_params.get('report_type', 'financial')
    date_range = request.query_params.get('date_range', 'last_month')
    
    if not tenant:
        return Response({
            'error': 'No tenant context found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # TODO: Generate actual report data based on type and date range
    if report_type == 'financial':
        data = {
            'total_revenue': 125000,
            'total_expenses': 85000,
            'net_income': 40000,
            'revenue_growth': 12.5,
            'expense_growth': 8.2
        }
    elif report_type == 'reconciliation':
        data = {
            'total_transactions': 1250,
            'matched_transactions': 1200,
            'unmatched_transactions': 50,
            'match_rate': 96.0,
            'processing_time_avg': 2.5
        }
    elif report_type == 'compliance':
        data = {
            'overall_score': 95,
            'requirements_met': 8,
            'requirements_pending': 2,
            'violations': 0,
            'last_audit_date': '2024-01-01'
        }
    else:
        data = {}
    
    return Response({
        'report_type': report_type,
        'date_range': date_range,
        'tenant_id': str(tenant.id),
        'generated_at': '2024-01-15T10:30:00Z',
        'data': data
    }, status=status.HTTP_200_OK)
