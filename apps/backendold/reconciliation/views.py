import logging
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.utils import timezone
from .models import (
    ReconciliationJob, ReconciliationResult, ReconciliationRule, AIModel,
    Transaction, AIMatch, AIExplanation, ReconciliationReport, MatchRule
)
from .serializers import (
    ReconciliationJobSerializer, ReconciliationResultSerializer, 
    ReconciliationRuleSerializer, AIModelSerializer, TransactionSerializer,
    AIMatchSerializer, AIExplanationSerializer, ReconciliationReportSerializer
)
from .matching_engine import MatchingEngine
from .report_generator import ReconciliationReportGenerator
from .manual_override import (
    accept_ai_match, reject_ai_match, create_manual_match, 
    resolve_explanation, batch_accept_matches, batch_reject_matches,
    get_match_suggestions
)

logger = logging.getLogger(__name__)


class ReconciliationJobListView(generics.ListCreateAPIView):
    """
    List and create reconciliation jobs
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        return ReconciliationJobSerializer
    
    def get_queryset(self):
        # Filter by tenant (you'll need to implement tenant filtering)
        return ReconciliationJob.objects.filter(
            created_by=self.request.user
        ).order_by('-created_at')
    
    def perform_create(self, serializer):
        # You'll need to get tenant from request context
        serializer.save(created_by=self.request.user)


class ReconciliationJobDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a reconciliation job
    """
    serializer_class = ReconciliationJobSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return ReconciliationJob.objects.filter(created_by=self.request.user)


class ReconciliationResultListView(generics.ListAPIView):
    """
    List reconciliation results for a job
    """
    serializer_class = ReconciliationResultSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        job_id = self.kwargs['job_id']
        job = get_object_or_404(ReconciliationJob, id=job_id, created_by=self.request.user)
        return ReconciliationResult.objects.filter(job=job)


class ReconciliationResultDetailView(generics.RetrieveUpdateAPIView):
    """
    Retrieve and update a reconciliation result
    """
    serializer_class = ReconciliationResultSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        job_id = self.kwargs['job_id']
        job = get_object_or_404(ReconciliationJob, id=job_id, created_by=self.request.user)
        return ReconciliationResult.objects.filter(job=job)


class ReconciliationRuleListView(generics.ListCreateAPIView):
    """
    List and create reconciliation rules
    """
    queryset = ReconciliationRule.objects.all()
    serializer_class = ReconciliationRuleSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class ReconciliationRuleDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a reconciliation rule
    """
    queryset = ReconciliationRule.objects.all()
    serializer_class = ReconciliationRuleSerializer
    permission_classes = [permissions.IsAuthenticated]


class AIModelListView(generics.ListCreateAPIView):
    """
    List and create AI models
    """
    queryset = AIModel.objects.all()
    serializer_class = AIModelSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class AIModelDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete an AI model
    """
    queryset = AIModel.objects.all()
    serializer_class = AIModelSerializer
    permission_classes = [permissions.IsAuthenticated]


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def reconciliation_stats(request):
    """
    Get reconciliation statistics
    """
    user = request.user
    
    # Calculate stats
    total_jobs = ReconciliationJob.objects.filter(created_by=user).count()
    active_jobs = ReconciliationJob.objects.filter(created_by=user, status='running').count()
    completed_jobs = ReconciliationJob.objects.filter(created_by=user, status='completed').count()
    failed_jobs = ReconciliationJob.objects.filter(created_by=user, status='failed').count()
    
    # Mock data for now
    stats = {
        'total_jobs': total_jobs,
        'active_jobs': active_jobs,
        'completed_jobs': completed_jobs,
        'failed_jobs': failed_jobs,
        'total_records_processed': 0,
        'total_matches_found': 0,
        'average_confidence_score': 0.0,
        'success_rate': 0.0,
    }
    
    return Response(stats)


# AI Matching Views

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def run_ai_matching(request, job_id):
    """
    Run AI matching for a reconciliation job
    """
    try:
        job = get_object_or_404(ReconciliationJob, id=job_id, tenant=request.user.tenant)
        
        if job.status == 'running':
            return Response({
                'error': 'Job is already running'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Update job status
        job.status = 'running'
        job.started_at = timezone.now()
        job.save()
        
        # Get source and target transactions
        source_transactions = list(Transaction.objects.filter(
            tenant=request.user.tenant,
            import_record__reconciliation_jobs=job,
            source_system=job.source_data.get('system', 'unknown')
        ))
        
        target_transactions = list(Transaction.objects.filter(
            tenant=request.user.tenant,
            import_record__reconciliation_jobs=job,
            source_system=job.target_data.get('system', 'unknown')
        ))
        
        if not source_transactions or not target_transactions:
            job.status = 'failed'
            job.save()
            return Response({
                'error': 'No transactions found for matching'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get AI model
        ai_model = AIModel.objects.filter(
            status='active'
        ).order_by('-created_at').first()
        
        # Run matching engine
        matching_engine = MatchingEngine(request.user.tenant.id, ai_model)
        results = matching_engine.find_matches(source_transactions, target_transactions, job)
        
        # Update job with results
        job.total_records = len(source_transactions) + len(target_transactions)
        job.matched_records = len(results['matches'])
        job.unmatched_records = len(results['unmatched_source']) + len(results['unmatched_target'])
        job.status = 'completed'
        job.completed_at = timezone.now()
        job.save()
        
        logger.info(f"AI matching completed for job {job_id}: {len(results['matches'])} matches found")
        
        return Response({
            'message': 'AI matching completed successfully',
            'job_id': str(job_id),
            'summary': results['summary'],
            'matches_found': len(results['matches']),
            'unmatched_source': len(results['unmatched_source']),
            'unmatched_target': len(results['unmatched_target']),
            'explanations_generated': len(results['explanations'])
        })
        
    except Exception as e:
        logger.error(f"Error running AI matching for job {job_id}: {str(e)}")
        
        # Update job status to failed
        try:
            job.status = 'failed'
            job.save()
        except:
            pass
        
        return Response({
            'error': 'Failed to run AI matching'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_ai_matches(request, job_id):
    """
    Get AI matches for a reconciliation job
    """
    try:
        job = get_object_or_404(ReconciliationJob, id=job_id, tenant=request.user.tenant)
        
        matches = AIMatch.objects.filter(
            tenant=request.user.tenant,
            source_transaction__import_record__reconciliation_jobs=job
        ).select_related('source_transaction', 'target_transaction', 'reviewed_by').order_by('-confidence_score')
        
        serializer = AIMatchSerializer(matches, many=True, context={'request': request})
        
        return Response({
            'job_id': str(job_id),
            'matches': serializer.data,
            'total_matches': matches.count(),
            'suggested_matches': matches.filter(status='suggested').count(),
            'accepted_matches': matches.filter(status='accepted').count(),
            'rejected_matches': matches.filter(status='rejected').count()
        })
        
    except Exception as e:
        logger.error(f"Error getting AI matches for job {job_id}: {str(e)}")
        return Response({
            'error': 'Failed to get AI matches'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_ai_explanations(request, job_id):
    """
    Get AI explanations for unmatched transactions
    """
    try:
        job = get_object_or_404(ReconciliationJob, id=job_id, tenant=request.user.tenant)
        
        explanations = AIExplanation.objects.filter(
            tenant=request.user.tenant,
            transaction__import_record__reconciliation_jobs=job
        ).select_related('transaction', 'resolved_by').order_by('-severity', '-created_at')
        
        serializer = AIExplanationSerializer(explanations, many=True, context={'request': request})
        
        return Response({
            'job_id': str(job_id),
            'explanations': serializer.data,
            'total_explanations': explanations.count(),
            'resolved_explanations': explanations.filter(is_resolved=True).count(),
            'unresolved_explanations': explanations.filter(is_resolved=False).count()
        })
        
    except Exception as e:
        logger.error(f"Error getting AI explanations for job {job_id}: {str(e)}")
        return Response({
            'error': 'Failed to get AI explanations'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def generate_reconciliation_report(request, job_id):
    """
    Generate a reconciliation report for a job
    """
    try:
        job = get_object_or_404(ReconciliationJob, id=job_id, tenant=request.user.tenant)
        
        report_type = request.data.get('report_type', 'standard')
        format_type = request.data.get('format', 'pdf')
        
        generator = ReconciliationReportGenerator(request.user.tenant.id)
        report = generator.generate_report(job, report_type, format_type)
        
        serializer = ReconciliationReportSerializer(report, context={'request': request})
        
        return Response({
            'message': 'Report generated successfully',
            'report': serializer.data
        })
        
    except Exception as e:
        logger.error(f"Error generating report for job {job_id}: {str(e)}")
        return Response({
            'error': 'Failed to generate report'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_reconciliation_versions(request, job_id):
    """
    Get version history for a reconciliation job
    """
    try:
        job = get_object_or_404(ReconciliationJob, id=job_id, tenant=request.user.tenant)
        
        versions = job.versions.order_by('-version_number')
        
        version_data = []
        for version in versions:
            version_data.append({
                'version_number': version.version_number,
                'description': version.description,
                'change_summary': version.change_summary,
                'created_at': version.created_at.isoformat(),
                'created_by': version.created_by.get_full_name() if version.created_by else None
            })
        
        return Response({
            'job_id': str(job_id),
            'versions': version_data,
            'total_versions': versions.count()
        })
        
    except Exception as e:
        logger.error(f"Error getting versions for job {job_id}: {str(e)}")
        return Response({
            'error': 'Failed to get version history'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_unmatched_transactions(request, job_id):
    """
    Get unmatched transactions for a reconciliation job
    """
    try:
        job = get_object_or_404(ReconciliationJob, id=job_id, tenant=request.user.tenant)
        
        unmatched_transactions = Transaction.objects.filter(
            tenant=request.user.tenant,
            import_record__reconciliation_jobs=job,
            status__in=['unmatched', 'pending']
        ).select_related('import_record').order_by('-transaction_date')
        
        serializer = TransactionSerializer(unmatched_transactions, many=True, context={'request': request})
        
        return Response({
            'job_id': str(job_id),
            'unmatched_transactions': serializer.data,
            'total_unmatched': unmatched_transactions.count()
        })
        
    except Exception as e:
        logger.error(f"Error getting unmatched transactions for job {job_id}: {str(e)}")
        return Response({
            'error': 'Failed to get unmatched transactions'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# Manual Override API endpoints (delegated to manual_override.py)
@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def accept_match(request, match_id):
    """Accept an AI match suggestion"""
    return accept_ai_match(request, match_id)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def reject_match(request, match_id):
    """Reject an AI match suggestion"""
    return reject_ai_match(request, match_id)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_match(request):
    """Create a manual match"""
    return create_manual_match(request)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def resolve_explanation_view(request, explanation_id):
    """Resolve an AI explanation"""
    return resolve_explanation(request, explanation_id)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def batch_accept(request):
    """Batch accept AI matches"""
    return batch_accept_matches(request)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def batch_reject(request):
    """Batch reject AI matches"""
    return batch_reject_matches(request)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def get_suggestions(request, transaction_id):
    """Get match suggestions for a transaction"""
    return get_match_suggestions(request, transaction_id)