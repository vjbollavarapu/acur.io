"""
Reconciliation AI Views

Views for AI-powered reconciliation, anomaly detection, and reporting.
"""

from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample
from drf_spectacular.types import OpenApiTypes
from django.utils import timezone
from tenants.middleware import get_current_tenant
from .models import ReconciliationJob, Transaction, ReconciliationResult
from .serializers import ReconciliationJobSerializer, ReconciliationResultSerializer
from .tasks import run_ai_reconciliation, flag_anomalies
from .ai_engine import AIReconciliationEngine
from .utils import calculate_reconciliation_metrics


@extend_schema(
    summary="Start AI Reconciliation Job",
    description="Start an AI-powered reconciliation job to match transactions",
    tags=["Reconciliation"],
    request={
        "application/json": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Job name"},
                "description": {"type": "string", "description": "Job description"},
                "source_system": {"type": "string", "enum": ["bank", "erp", "manual"]},
                "target_system": {"type": "string", "enum": ["bank", "erp", "manual"]},
                "ai_model": {"type": "string", "default": "default"},
                "confidence_threshold": {"type": "number", "default": 0.8, "minimum": 0.0, "maximum": 1.0},
                "auto_approve_threshold": {"type": "number", "default": 0.95, "minimum": 0.0, "maximum": 1.0}
            },
            "required": ["name", "source_system", "target_system"]
        }
    },
    responses={
        201: {
            "description": "Reconciliation job started",
            "examples": {
                "application/json": {
                    "job_id": "uuid",
                    "status": "pending",
                    "message": "Reconciliation job started successfully"
                }
            }
        }
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def start_reconciliation_job(request):
    """Start an AI-powered reconciliation job"""
    tenant = get_current_tenant()
    
    if not tenant:
        return Response({
            'error': 'No tenant context found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Get request data
        name = request.data.get('name')
        description = request.data.get('description', '')
        source_system = request.data.get('source_system')
        target_system = request.data.get('target_system')
        ai_model = request.data.get('ai_model', 'default')
        confidence_threshold = float(request.data.get('confidence_threshold', 0.8))
        auto_approve_threshold = float(request.data.get('auto_approve_threshold', 0.95))
        
        # Validate required fields
        if not name or not source_system or not target_system:
            return Response({
                'error': 'Missing required fields: name, source_system, target_system'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if source and target are different
        if source_system == target_system:
            return Response({
                'error': 'Source and target systems must be different'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create reconciliation job
        job = ReconciliationJob.objects.create(
            name=name,
            description=description,
            tenant=tenant,
            created_by=request.user,
            ai_model=ai_model,
            confidence_threshold=confidence_threshold,
            source_data={'system': source_system},
            target_data={'system': target_system},
            config={
                'auto_approve_threshold': auto_approve_threshold,
                'enable_fuzzy_matching': True,
                'fuzzy_threshold': 0.7
            }
        )
        
        # Start background task
        run_ai_reconciliation.delay(str(job.id))
        
        return Response({
            'job_id': str(job.id),
            'status': 'pending',
            'message': 'Reconciliation job started successfully'
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response({
            'error': 'Failed to start reconciliation job',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(
    summary="Get Reconciliation Job Status",
    description="Get the status and results of a reconciliation job",
    tags=["Reconciliation"],
    responses={
        200: {
            "description": "Job status and results",
            "examples": {
                "application/json": {
                    "job_id": "uuid",
                    "status": "completed",
                    "total_records": 150,
                    "matched_records": 120,
                    "unmatched_records": 30,
                    "match_rate": 80.0
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_reconciliation_job_status(request, job_id):
    """Get reconciliation job status and results"""
    tenant = get_current_tenant()
    
    if not tenant:
        return Response({
            'error': 'No tenant context found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        job = ReconciliationJob.objects.get(id=job_id, tenant=tenant)
        serializer = ReconciliationJobSerializer(job)
        
        # Calculate additional metrics
        metrics = calculate_reconciliation_metrics(
            job.matched_records, 
            job.total_records
        )
        
        response_data = serializer.data
        response_data.update(metrics)
        
        return Response(response_data, status=status.HTTP_200_OK)
        
    except ReconciliationJob.DoesNotExist:
        return Response({
            'error': 'Reconciliation job not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'error': 'Failed to get job status',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(
    summary="List Reconciliation Jobs",
    description="Get list of all reconciliation jobs for the tenant",
    tags=["Reconciliation"],
    parameters=[
        OpenApiParameter(
            name='status',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            description='Filter by status',
            enum=['pending', 'running', 'completed', 'failed', 'cancelled']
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
            "description": "List of reconciliation jobs",
            "examples": {
                "application/json": {
                    "count": 5,
                    "results": [
                        {
                            "id": "uuid",
                            "name": "Bank vs ERP Reconciliation",
                            "status": "completed",
                            "match_rate": 85.5
                        }
                    ]
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_reconciliation_jobs(request):
    """List all reconciliation jobs for the tenant"""
    tenant = get_current_tenant()
    
    if not tenant:
        return Response({
            'error': 'No tenant context found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        jobs = ReconciliationJob.objects.filter(tenant=tenant).order_by('-created_at')
        
        # Apply filters
        status_filter = request.query_params.get('status')
        if status_filter:
            jobs = jobs.filter(status=status_filter)
        
        # Apply limit
        limit = int(request.query_params.get('limit', 20))
        jobs = jobs[:limit]
        
        serializer = ReconciliationJobSerializer(jobs, many=True)
        
        # Add metrics to each job
        results = []
        for job_data in serializer.data:
            metrics = calculate_reconciliation_metrics(
                job_data['matched_records'], 
                job_data['total_records']
            )
            job_data.update(metrics)
            results.append(job_data)
        
        return Response({
            'count': len(results),
            'results': results
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'error': 'Failed to list reconciliation jobs',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(
    summary="Get Reconciliation Results",
    description="Get detailed results for a reconciliation job",
    tags=["Reconciliation"],
    parameters=[
        OpenApiParameter(
            name='match_type',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            description='Filter by match type',
            enum=['exact', 'fuzzy', 'ai_suggested', 'manual', 'unmatched']
        ),
        OpenApiParameter(
            name='min_confidence',
            type=OpenApiTypes.FLOAT,
            location=OpenApiParameter.QUERY,
            description='Minimum confidence score',
            default=0.0
        ),
        OpenApiParameter(
            name='limit',
            type=OpenApiTypes.INT,
            location=OpenApiParameter.QUERY,
            description='Number of records to return',
            default=50
        )
    ],
    responses={
        200: {
            "description": "Reconciliation results",
            "examples": {
                "application/json": {
                    "count": 120,
                    "results": [
                        {
                            "id": "uuid",
                            "match_type": "ai_suggested",
                            "confidence_score": 0.95,
                            "source_data": {...},
                            "target_data": {...}
                        }
                    ]
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_reconciliation_results(request, job_id):
    """Get detailed reconciliation results for a job"""
    tenant = get_current_tenant()
    
    if not tenant:
        return Response({
            'error': 'No tenant context found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Verify job belongs to tenant
        job = ReconciliationJob.objects.get(id=job_id, tenant=tenant)
        
        # Get results
        results = ReconciliationResult.objects.filter(job=job)
        
        # Apply filters
        match_type = request.query_params.get('match_type')
        if match_type:
            results = results.filter(match_type=match_type)
        
        min_confidence = float(request.query_params.get('min_confidence', 0.0))
        results = results.filter(confidence_score__gte=min_confidence)
        
        # Apply limit
        limit = int(request.query_params.get('limit', 50))
        results = results[:limit]
        
        serializer = ReconciliationResultSerializer(results, many=True)
        
        return Response({
            'count': len(serializer.data),
            'results': serializer.data
        }, status=status.HTTP_200_OK)
        
    except ReconciliationJob.DoesNotExist:
        return Response({
            'error': 'Reconciliation job not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'error': 'Failed to get reconciliation results',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(
    summary="Flag Anomalies",
    description="Run AI analysis to flag anomalous transactions",
    tags=["Reconciliation"],
    responses={
        200: {
            "description": "Anomaly detection completed",
            "examples": {
                "application/json": {
                    "flagged_count": 15,
                    "total_analyzed": 500,
                    "message": "Anomaly detection completed"
                }
            }
        }
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def flag_anomalies_endpoint(request):
    """Flag anomalous transactions using AI analysis"""
    tenant = get_current_tenant()
    
    if not tenant:
        return Response({
            'error': 'No tenant context found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Start background task for anomaly detection
        task = flag_anomalies.delay(str(tenant.id))
        
        return Response({
            'task_id': task.id,
            'message': 'Anomaly detection started',
            'status': 'processing'
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'error': 'Failed to start anomaly detection',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(
    summary="Get Flagged Transactions",
    description="Get list of transactions flagged as anomalies",
    tags=["Reconciliation"],
    parameters=[
        OpenApiParameter(
            name='limit',
            type=OpenApiTypes.INT,
            location=OpenApiParameter.QUERY,
            description='Number of records to return',
            default=50
        )
    ],
    responses={
        200: {
            "description": "Flagged transactions",
            "examples": {
                "application/json": {
                    "count": 15,
                    "results": [
                        {
                            "id": "uuid",
                            "transaction_id": "TXN001",
                            "amount": 1000.00,
                            "flag_reason": "AI detected anomaly (score: 0.85)",
                            "transaction_date": "2024-01-15"
                        }
                    ]
                }
            }
        }
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_flagged_transactions(request):
    """Get transactions flagged as anomalies"""
    tenant = get_current_tenant()
    
    if not tenant:
        return Response({
            'error': 'No tenant context found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Get flagged transactions
        flagged_transactions = Transaction.objects.filter(
            tenant=tenant,
            is_flagged=True
        ).order_by('-created_at')
        
        # Apply limit
        limit = int(request.query_params.get('limit', 50))
        flagged_transactions = flagged_transactions[:limit]
        
        from .serializers import TransactionSerializer
        serializer = TransactionSerializer(flagged_transactions, many=True)
        
        return Response({
            'count': len(serializer.data),
            'results': serializer.data
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        return Response({
            'error': 'Failed to get flagged transactions',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@extend_schema(
    summary="Generate Reconciliation Report",
    description="Generate a comprehensive reconciliation report with AI explanations",
    tags=["Reconciliation"],
    request={
        "application/json": {
            "type": "object",
            "properties": {
                "job_id": {"type": "string", "format": "uuid"},
                "report_type": {"type": "string", "enum": ["summary", "detailed", "anomalies"], "default": "summary"},
                "include_ai_analysis": {"type": "boolean", "default": True},
                "format": {"type": "string", "enum": ["json", "csv", "pdf"], "default": "json"}
            },
            "required": ["job_id"]
        }
    },
    responses={
        200: {
            "description": "Reconciliation report",
            "examples": {
                "application/json": {
                    "report_id": "uuid",
                    "job_id": "uuid",
                    "report_type": "summary",
                    "generated_at": "2024-01-15T10:30:00Z",
                    "summary": {
                        "total_transactions": 150,
                        "matched_transactions": 120,
                        "unmatched_transactions": 30,
                        "match_rate": 80.0
                    },
                    "ai_insights": [
                        "High confidence matches found for 95% of transactions",
                        "Common unmatched pattern: weekend transactions"
                    ]
                }
            }
        }
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_reconciliation_report(request):
    """Generate a comprehensive reconciliation report with AI explanations"""
    tenant = get_current_tenant()
    
    if not tenant:
        return Response({
            'error': 'No tenant context found'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        job_id = request.data.get('job_id')
        report_type = request.data.get('report_type', 'summary')
        include_ai_analysis = request.data.get('include_ai_analysis', True)
        format_type = request.data.get('format', 'json')
        
        if not job_id:
            return Response({
                'error': 'job_id is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get reconciliation job
        job = ReconciliationJob.objects.get(id=job_id, tenant=tenant)
        
        # Get results
        results = ReconciliationResult.objects.filter(job=job)
        
        # Generate report based on type
        if report_type == 'summary':
            report = generate_summary_report(job, results, include_ai_analysis)
        elif report_type == 'detailed':
            report = generate_detailed_report(job, results, include_ai_analysis)
        elif report_type == 'anomalies':
            report = generate_anomalies_report(job, results, include_ai_analysis)
        else:
            return Response({
                'error': 'Invalid report type'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response(report, status=status.HTTP_200_OK)
        
    except ReconciliationJob.DoesNotExist:
        return Response({
            'error': 'Reconciliation job not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'error': 'Failed to generate report',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


def generate_summary_report(job, results, include_ai_analysis):
    """Generate summary reconciliation report"""
    metrics = calculate_reconciliation_metrics(job.matched_records, job.total_records)
    
    report = {
        'report_id': str(job.id),
        'job_id': str(job.id),
        'report_type': 'summary',
        'generated_at': timezone.now().isoformat(),
        'job_name': job.name,
        'summary': {
            'total_transactions': job.total_records,
            'matched_transactions': job.matched_records,
            'unmatched_transactions': job.unmatched_records,
            'match_rate': metrics['match_rate'],
            'flag_rate': metrics['flag_rate']
        }
    }
    
    if include_ai_analysis:
        report['ai_insights'] = generate_ai_insights(job, results)
    
    return report


def generate_detailed_report(job, results, include_ai_analysis):
    """Generate detailed reconciliation report"""
    summary_report = generate_summary_report(job, results, include_ai_analysis)
    
    # Add detailed breakdown
    summary_report['report_type'] = 'detailed'
    summary_report['detailed_breakdown'] = {
        'by_match_type': {},
        'by_confidence_range': {},
        'processing_time': str(job.completed_at - job.started_at) if job.completed_at and job.started_at else None
    }
    
    # Analyze by match type
    for result in results:
        match_type = result.match_type
        if match_type not in summary_report['detailed_breakdown']['by_match_type']:
            summary_report['detailed_breakdown']['by_match_type'][match_type] = 0
        summary_report['detailed_breakdown']['by_match_type'][match_type] += 1
    
    return summary_report


def generate_anomalies_report(job, results, include_ai_analysis):
    """Generate anomalies-focused report"""
    summary_report = generate_summary_report(job, results, include_ai_analysis)
    
    summary_report['report_type'] = 'anomalies'
    summary_report['anomalies'] = {
        'flagged_transactions': [],
        'unusual_patterns': [],
        'recommendations': []
    }
    
    # Get flagged transactions
    flagged_transactions = Transaction.objects.filter(
        tenant=job.tenant,
        is_flagged=True
    )
    
    for txn in flagged_transactions:
        summary_report['anomalies']['flagged_transactions'].append({
            'transaction_id': txn.transaction_id,
            'amount': float(txn.amount),
            'date': txn.transaction_date.isoformat(),
            'flag_reason': txn.flag_reason
        })
    
    return summary_report


def generate_ai_insights(job, results):
    """Generate AI insights for the reconciliation"""
    insights = []
    
    # Calculate match rate insights
    if job.matched_records > 0:
        high_confidence_matches = results.filter(confidence_score__gte=0.9).count()
        if high_confidence_matches > 0:
            insights.append(f"High confidence matches found for {high_confidence_matches} transactions")
    
    # Analyze unmatched patterns
    if job.unmatched_records > 0:
        insights.append(f"{job.unmatched_records} transactions require manual review")
    
    # Performance insights
    if job.completed_at and job.started_at:
        processing_time = job.completed_at - job.started_at
        insights.append(f"Processing completed in {processing_time}")
    
    return insights
