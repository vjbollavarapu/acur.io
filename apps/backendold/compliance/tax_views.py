"""
Compliance Tax Views

Views for tax rule engine, AI compliance checks, and tax report generation.
"""

from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample
from drf_spectacular.types import OpenApiTypes
from django.utils import timezone
from django.db.models import Q
from tenants.middleware import get_current_tenant
from .models import (
    TaxJurisdiction, TaxRule, TaxReport, TaxCalculation,
    ComplianceCheck, ComplianceWorkflow
)
from .serializers import (
    TaxJurisdictionSerializer, TaxRuleSerializer, TaxReportSerializer,
    TaxCalculationSerializer, ComplianceCheckSerializer
)
from .tax_engine import TaxCalculationEngine
from .ai_compliance import AIComplianceChecker
from .tasks import run_compliance_check, generate_tax_report


@extend_schema(
    summary="List Tax Jurisdictions",
    description="Get list of available tax jurisdictions",
    tags=["Compliance"],
    parameters=[
        OpenApiParameter(
            name='jurisdiction_type',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            description='Filter by jurisdiction type',
            enum=['country', 'state', 'city', 'special']
        ),
        OpenApiParameter(
            name='tax_type',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            description='Filter by supported tax type',
            enum=['income', 'vat', 'gst', 'sales', 'payroll', 'property', 'corporate']
        )
    ],
    responses={
        200: {
            "description": "List of tax jurisdictions",
            "examples": {
                "application/json": {
                    "count": 5,
                    "results": [
                        {
                            "id": 1,
                            "name": "United States",
                            "code": "US",
                            "jurisdiction_type": "country",
                            "currency": "USD",
                            "supported_tax_types": ["income", "sales", "payroll"]
                        }
                    ]
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_tax_jurisdictions(request):
    """Get list of available tax jurisdictions"""
    tenant = get_current_tenant()
    
    if not tenant:
        return Response({
            'error': 'No tenant context found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        jurisdictions = TaxJurisdiction.objects.filter(is_active=True)
        
        # Apply filters
        jurisdiction_type = request.query_params.get('jurisdiction_type')
        if jurisdiction_type:
            jurisdictions = jurisdictions.filter(jurisdiction_type=jurisdiction_type)
        
        tax_type = request.query_params.get('tax_type')
        if tax_type:
            # Filter by jurisdictions that have rules for this tax type
            jurisdictions = jurisdictions.filter(tax_rules__tax_type=tax_type).distinct()
        
        serializer = TaxJurisdictionSerializer(jurisdictions, many=True)
        
        return Response({
            'count': len(serializer.data),
            'results': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'error': 'Failed to list tax jurisdictions',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(
    summary="List Tax Rules",
    description="Get list of tax rules for a jurisdiction",
    tags=["Compliance"],
    parameters=[
        OpenApiParameter(
            name='jurisdiction_id',
            type=OpenApiTypes.INT,
            location=OpenApiParameter.QUERY,
            description='Filter by jurisdiction ID',
            required=True
        ),
        OpenApiParameter(
            name='tax_type',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            description='Filter by tax type',
            enum=['income', 'vat', 'gst', 'sales', 'payroll', 'property', 'corporate']
        ),
        OpenApiParameter(
            name='rule_type',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            description='Filter by rule type',
            enum=['rate', 'threshold', 'exemption', 'deduction', 'calculation', 'validation']
        )
    ],
    responses={
        200: {
            "description": "List of tax rules",
            "examples": {
                "application/json": {
                    "count": 10,
                    "results": [
                        {
                            "id": 1,
                            "name": "Standard VAT Rate",
                            "rule_type": "rate",
                            "tax_type": "vat",
                            "priority": 100,
                            "is_active": True
                        }
                    ]
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_tax_rules(request):
    """Get list of tax rules for a jurisdiction"""
    tenant = get_current_tenant()
    
    if not tenant:
        return Response({
            'error': 'No tenant context found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        jurisdiction_id = request.query_params.get('jurisdiction_id')
        if not jurisdiction_id:
            return Response({
                'error': 'jurisdiction_id is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get rules for the jurisdiction
        rules = TaxRule.objects.filter(
            jurisdiction_id=jurisdiction_id,
            is_active=True,
            effective_date__lte=timezone.now().date()
        ).filter(
            Q(expiry_date__isnull=True) | Q(expiry_date__gte=timezone.now().date())
        )
        
        # Apply filters
        tax_type = request.query_params.get('tax_type')
        if tax_type:
            rules = rules.filter(tax_type=tax_type)
        
        rule_type = request.query_params.get('rule_type')
        if rule_type:
            rules = rules.filter(rule_type=rule_type)
        
        serializer = TaxRuleSerializer(rules, many=True)
        
        return Response({
            'count': len(serializer.data),
            'results': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'error': 'Failed to list tax rules',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(
    summary="Create Tax Rule",
    description="Create a new tax rule for a jurisdiction",
    tags=["Compliance"],
    request={
        "application/json": {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "description": {"type": "string"},
                "rule_type": {"type": "string", "enum": ["rate", "threshold", "exemption", "deduction", "calculation", "validation"]},
                "tax_type": {"type": "string", "enum": ["income", "vat", "gst", "sales", "payroll", "property", "corporate"]},
                "jurisdiction_id": {"type": "integer"},
                "conditions": {"type": "object"},
                "calculation_logic": {"type": "object"},
                "parameters": {"type": "object"},
                "priority": {"type": "integer", "default": 100},
                "effective_date": {"type": "string", "format": "date"}
            },
            "required": ["name", "rule_type", "tax_type", "jurisdiction_id", "effective_date"]
        }
    },
    responses={
        201: {
            "description": "Tax rule created successfully",
            "examples": {
                "application/json": {
                    "id": 1,
                    "name": "Standard VAT Rate",
                    "rule_type": "rate",
                    "tax_type": "vat",
                    "status": "created"
                }
            }
        }
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_tax_rule(request):
    """Create a new tax rule"""
    tenant = get_current_tenant()
    
    if not tenant:
        return Response({
            'error': 'No tenant context found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Validate jurisdiction exists
        jurisdiction_id = request.data.get('jurisdiction_id')
        try:
            jurisdiction = TaxJurisdiction.objects.get(id=jurisdiction_id)
        except TaxJurisdiction.DoesNotExist:
            return Response({
                'error': 'Invalid jurisdiction ID'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create tax rule
        rule = TaxRule.objects.create(
            name=request.data.get('name'),
            description=request.data.get('description', ''),
            rule_type=request.data.get('rule_type'),
            tax_type=request.data.get('tax_type'),
            jurisdiction=jurisdiction,
            conditions=request.data.get('conditions', {}),
            calculation_logic=request.data.get('calculation_logic', {}),
            parameters=request.data.get('parameters', {}),
            priority=request.data.get('priority', 100),
            effective_date=request.data.get('effective_date'),
            created_by=request.user,
            tenant=tenant
        )
        
        serializer = TaxRuleSerializer(rule)
        
        return Response({
            'id': rule.id,
            'name': rule.name,
            'rule_type': rule.rule_type,
            'tax_type': rule.tax_type,
            'status': 'created'
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response({
            'error': 'Failed to create tax rule',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(
    summary="Run AI Compliance Check",
    description="Run AI-powered pre-filing compliance checks",
    tags=["Compliance"],
    request={
        "application/json": {
            "type": "object",
            "properties": {
                "check_type": {"type": "string", "enum": ["vat", "gst", "income_tax", "payroll", "general"]},
                "jurisdiction_id": {"type": "integer"},
                "reporting_period_start": {"type": "string", "format": "date"},
                "reporting_period_end": {"type": "string", "format": "date"},
                "data_source": {"type": "string", "description": "Source of data to check"},
                "include_recommendations": {"type": "boolean", "default": True}
            },
            "required": ["check_type", "jurisdiction_id", "reporting_period_start", "reporting_period_end"]
        }
    },
    responses={
        200: {
            "description": "Compliance check started",
            "examples": {
                "application/json": {
                    "check_id": "uuid",
                    "status": "running",
                    "message": "Compliance check started successfully"
                }
            }
        }
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def run_ai_compliance_check(request):
    """Run AI-powered compliance check"""
    tenant = get_current_tenant()
    
    if not tenant:
        return Response({
            'error': 'No tenant context found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        check_type = request.data.get('check_type')
        jurisdiction_id = request.data.get('jurisdiction_id')
        reporting_period_start = request.data.get('reporting_period_start')
        reporting_period_end = request.data.get('reporting_period_end')
        data_source = request.data.get('data_source', 'transactions')
        include_recommendations = request.data.get('include_recommendations', True)
        
        # Validate required fields
        if not all([check_type, jurisdiction_id, reporting_period_start, reporting_period_end]):
            return Response({
                'error': 'Missing required fields: check_type, jurisdiction_id, reporting_period_start, reporting_period_end'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate jurisdiction
        try:
            jurisdiction = TaxJurisdiction.objects.get(id=jurisdiction_id)
        except TaxJurisdiction.DoesNotExist:
            return Response({
                'error': 'Invalid jurisdiction ID'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create compliance check record
        check = ComplianceCheck.objects.create(
            name=f"AI {check_type.title()} Compliance Check",
            description=f"AI-powered compliance check for {jurisdiction.name}",
            check_type=check_type,
            rules=[],  # Will be populated by AI
            threshold=0.8,
            created_by=request.user,
            tenant=tenant
        )
        
        # Start background task
        run_compliance_check.delay(
            str(check.id),
            check_type,
            jurisdiction_id,
            reporting_period_start,
            reporting_period_end,
            data_source,
            include_recommendations
        )
        
        return Response({
            'check_id': str(check.id),
            'status': 'running',
            'message': 'Compliance check started successfully'
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'error': 'Failed to start compliance check',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(
    summary="Get Compliance Check Results",
    description="Get results of a compliance check",
    tags=["Compliance"],
    responses={
        200: {
            "description": "Compliance check results",
            "examples": {
                "application/json": {
                    "check_id": "uuid",
                    "status": "completed",
                    "issues_found": 3,
                    "recommendations": [
                        "Verify VAT calculation for Q4 transactions",
                        "Check exemption certificates for international sales"
                    ],
                    "compliance_score": 85.5
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_compliance_check_results(request, check_id):
    """Get compliance check results"""
    tenant = get_current_tenant()
    
    if not tenant:
        return Response({
            'error': 'No tenant context found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        check = ComplianceCheck.objects.get(id=check_id, tenant=tenant)
        serializer = ComplianceCheckSerializer(check)
        
        # Calculate compliance score
        total_issues = len(check.issues_found)
        compliance_score = max(0, 100 - (total_issues * 5))  # Simple scoring
        
        response_data = serializer.data
        response_data['compliance_score'] = compliance_score
        
        return Response(response_data, status=status.HTTP_200_OK)
        
    except ComplianceCheck.DoesNotExist:
        return Response({
            'error': 'Compliance check not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'error': 'Failed to get compliance check results',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(
    summary="Generate Tax Report",
    description="Generate tax-ready reports (VAT, GST, Income Tax)",
    tags=["Compliance"],
    request={
        "application/json": {
            "type": "object",
            "properties": {
                "report_type": {"type": "string", "enum": ["vat_return", "gst_return", "income_tax", "payroll_tax", "corporate_tax", "sales_tax"]},
                "jurisdiction_id": {"type": "integer"},
                "reporting_period_start": {"type": "string", "format": "date"},
                "reporting_period_end": {"type": "string", "format": "date"},
                "due_date": {"type": "string", "format": "date"},
                "include_calculations": {"type": "boolean", "default": True},
                "format": {"type": "string", "enum": ["pdf", "excel", "json"], "default": "pdf"}
            },
            "required": ["report_type", "jurisdiction_id", "reporting_period_start", "reporting_period_end", "due_date"]
        }
    },
    responses={
        201: {
            "description": "Tax report generation started",
            "examples": {
                "application/json": {
                    "report_id": "uuid",
                    "status": "generating",
                    "message": "Tax report generation started successfully"
                }
            }
        }
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_tax_report_endpoint(request):
    """Generate tax-ready reports"""
    tenant = get_current_tenant()
    
    if not tenant:
        return Response({
            'error': 'No tenant context found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        report_type = request.data.get('report_type')
        jurisdiction_id = request.data.get('jurisdiction_id')
        reporting_period_start = request.data.get('reporting_period_start')
        reporting_period_end = request.data.get('reporting_period_end')
        due_date = request.data.get('due_date')
        include_calculations = request.data.get('include_calculations', True)
        format_type = request.data.get('format', 'pdf')
        
        # Validate required fields
        required_fields = [report_type, jurisdiction_id, reporting_period_start, reporting_period_end, due_date]
        if not all(required_fields):
            return Response({
                'error': 'Missing required fields: report_type, jurisdiction_id, reporting_period_start, reporting_period_end, due_date'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Validate jurisdiction
        try:
            jurisdiction = TaxJurisdiction.objects.get(id=jurisdiction_id)
        except TaxJurisdiction.DoesNotExist:
            return Response({
                'error': 'Invalid jurisdiction ID'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create tax report record
        report = TaxReport.objects.create(
            name=f"{report_type.replace('_', ' ').title()} - {jurisdiction.name}",
            report_type=report_type,
            jurisdiction=jurisdiction,
            reporting_period_start=reporting_period_start,
            reporting_period_end=reporting_period_end,
            due_date=due_date,
            created_by=request.user,
            tenant=tenant
        )
        
        # Start background task for report generation
        generate_tax_report.delay(
            str(report.id),
            report_type,
            jurisdiction_id,
            reporting_period_start,
            reporting_period_end,
            include_calculations,
            format_type
        )
        
        return Response({
            'report_id': str(report.id),
            'status': 'generating',
            'message': 'Tax report generation started successfully'
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response({
            'error': 'Failed to start tax report generation',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(
    summary="Get Tax Report Status",
    description="Get status and details of a tax report",
    tags=["Compliance"],
    responses={
        200: {
            "description": "Tax report status",
            "examples": {
                "application/json": {
                    "report_id": "uuid",
                    "status": "calculated",
                    "report_type": "vat_return",
                    "jurisdiction": "United States",
                    "total_tax_liability": 15000.00,
                    "calculations_count": 25
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_tax_report_status(request, report_id):
    """Get tax report status and details"""
    tenant = get_current_tenant()
    
    if not tenant:
        return Response({
            'error': 'No tenant context found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        report = TaxReport.objects.get(id=report_id, tenant=tenant)
        serializer = TaxReportSerializer(report)
        
        # Add additional details
        response_data = serializer.data
        response_data['jurisdiction'] = report.jurisdiction.name
        response_data['calculations_count'] = report.calculations.count()
        
        # Calculate total tax liability
        total_liability = report.calculations.filter(
            calculation_type='tax_liability'
        ).aggregate(
            total=models.Sum('calculated_amount')
        )['total'] or 0
        
        response_data['total_tax_liability'] = float(total_liability)
        
        return Response(response_data, status=status.HTTP_200_OK)
        
    except TaxReport.DoesNotExist:
        return Response({
            'error': 'Tax report not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'error': 'Failed to get tax report status',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(
    summary="List Tax Reports",
    description="Get list of tax reports for the tenant",
    tags=["Compliance"],
    parameters=[
        OpenApiParameter(
            name='status',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            description='Filter by status',
            enum=['draft', 'calculated', 'reviewed', 'approved', 'filed', 'accepted', 'rejected']
        ),
        OpenApiParameter(
            name='report_type',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            description='Filter by report type',
            enum=['vat_return', 'gst_return', 'income_tax', 'payroll_tax', 'corporate_tax', 'sales_tax']
        ),
        OpenApiParameter(
            name='limit',
            type=OpenApiTypes.INT,
            location=OpenApiParameter.QUERY,
            description='Number of records to return',
            default=20
        )
    ],
    responses={
        200: {
            "description": "List of tax reports",
            "examples": {
                "application/json": {
                    "count": 5,
                    "results": [
                        {
                            "id": "uuid",
                            "name": "VAT Return - United States",
                            "report_type": "vat_return",
                            "status": "calculated",
                            "due_date": "2024-01-31"
                        }
                    ]
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_tax_reports(request):
    """List tax reports for the tenant"""
    tenant = get_current_tenant()
    
    if not tenant:
        return Response({
            'error': 'No tenant context found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        reports = TaxReport.objects.filter(tenant=tenant).order_by('-created_at')
        
        # Apply filters
        status_filter = request.query_params.get('status')
        if status_filter:
            reports = reports.filter(status=status_filter)
        
        report_type = request.query_params.get('report_type')
        if report_type:
            reports = reports.filter(report_type=report_type)
        
        # Apply limit
        limit = int(request.query_params.get('limit', 20))
        reports = reports[:limit]
        
        serializer = TaxReportSerializer(reports, many=True)
        
        return Response({
            'count': len(serializer.data),
            'results': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'error': 'Failed to list tax reports',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
