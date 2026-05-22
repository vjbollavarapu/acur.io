"""
Health monitoring views for system status and diagnostics.

Provides endpoints for health checks, system metrics, and monitoring.
"""

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.http import JsonResponse
from django.views.decorators.cache import cache_page
from django.utils.decorators import method_decorator
import logging

from .health_monitoring import get_system_health, get_quick_health
from .models import SystemConfiguration
from .rate_limiting import health_check_rate_limit, api_rate_limit

logger = logging.getLogger(__name__)


@api_view(['GET'])
@permission_classes([AllowAny])
@health_check_rate_limit
def health_check(request):
    """
    Basic health check endpoint for load balancers and monitoring.
    
    Returns:
        Simple health status
    """
    try:
        health = get_quick_health()
        
        if health['status'] == 'healthy':
            return Response(health, status=status.HTTP_200_OK)
        else:
            return Response(health, status=status.HTTP_503_SERVICE_UNAVAILABLE)
            
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return Response({
            'status': 'unhealthy',
            'message': f'Health check failed: {str(e)}',
            'timestamp': timezone.now().isoformat()
        }, status=status.HTTP_503_SERVICE_UNAVAILABLE)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
@api_rate_limit
@cache_page(60)  # Cache for 1 minute
def detailed_health(request):
    """
    Detailed health check with comprehensive system metrics.
    
    Requires authentication and provides detailed diagnostics.
    """
    try:
        health = get_system_health()
        
        # Determine HTTP status based on overall health
        if health['overall_status'] == 'healthy':
            http_status = status.HTTP_200_OK
        elif health['overall_status'] == 'degraded':
            http_status = status.HTTP_200_OK  # Still operational
        else:
            http_status = status.HTTP_503_SERVICE_UNAVAILABLE
        
        return Response(health, status=http_status)
        
    except Exception as e:
        logger.error(f"Detailed health check failed: {str(e)}")
        return Response({
            'overall_status': 'unhealthy',
            'message': f'Health check failed: {str(e)}',
            'timestamp': timezone.now().isoformat(),
            'critical_issues': [f'Health check error: {str(e)}'],
            'warnings': [],
            'checks': {}
        }, status=status.HTTP_503_SERVICE_UNAVAILABLE)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
@api_rate_limit
def system_metrics(request):
    """
    Get system performance metrics and statistics.
    
    Returns:
        System metrics including database stats, AI performance, etc.
    """
    try:
        from django.db import connection
        from django.core.cache import cache
        from accounts.models import Tenant, User
        from reconciliation.models import Transaction, MatchResult, ReviewQueue
        from advisory.models import AdvisoryInsight
        from audit_trail.models import AuditLog
        
        # Database metrics
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM accounts_tenant WHERE is_active = 1")
            active_tenants = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM accounts_user")
            total_users = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM reconciliation_transaction")
            total_transactions = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM reconciliation_matchresult")
            total_matches = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM reconciliation_reviewqueue WHERE decision = 'PENDING'")
            pending_reviews = cursor.fetchone()[0]
        
        # Recent activity (last 24 hours)
        from django.utils import timezone
        from datetime import timedelta
        
        last_24h = timezone.now() - timedelta(hours=24)
        
        recent_transactions = Transaction.objects.filter(
            created_at__gte=last_24h
        ).count()
        
        recent_matches = MatchResult.objects.filter(
            created_at__gte=last_24h
        ).count()
        
        recent_insights = AdvisoryInsight.objects.filter(
            created_at__gte=last_24h
        ).count()
        
        # AI Engine metrics (if available)
        ai_metrics = {}
        try:
            from core.services.ai_client import check_ai_engine_health_sync
            ai_health = check_ai_engine_health_sync()
            ai_metrics = {
                'status': ai_health.get('status', 'unknown'),
                'services': ai_health.get('services', {})
            }
        except Exception as e:
            ai_metrics = {
                'status': 'unavailable',
                'error': str(e)
            }
        
        # Cache metrics
        cache_metrics = {}
        try:
            cache_info = cache._cache.get_client().info()
            cache_metrics = {
                'memory_usage': cache_info.get('used_memory_human', 'Unknown'),
                'connected_clients': cache_info.get('connected_clients', 0),
                'keyspace_hits': cache_info.get('keyspace_hits', 0),
                'keyspace_misses': cache_info.get('keyspace_misses', 0)
            }
        except Exception as e:
            cache_metrics = {'error': str(e)}
        
        metrics = {
            'timestamp': timezone.now().isoformat(),
            'database': {
                'active_tenants': active_tenants,
                'total_users': total_users,
                'total_transactions': total_transactions,
                'total_matches': total_matches,
                'pending_reviews': pending_reviews
            },
            'activity_24h': {
                'new_transactions': recent_transactions,
                'new_matches': recent_matches,
                'new_insights': recent_insights
            },
            'ai_engine': ai_metrics,
            'cache': cache_metrics,
            'system': {
                'django_version': '4.2.16',
                'python_version': '3.11',
                'debug_mode': settings.DEBUG
            }
        }
        
        return Response(metrics, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"System metrics failed: {str(e)}")
        return Response({
            'error': f'Metrics collection failed: {str(e)}',
            'timestamp': timezone.now().isoformat()
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
@api_rate_limit
def tenant_health(request):
    """
    Get health metrics for the current tenant.
    
    Returns:
        Tenant-specific health metrics
    """
    try:
        tenant_id = getattr(request, 'tenant_id', None)
        if not tenant_id:
            return Response({
                'error': 'Tenant context required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        from django.utils import timezone
        from datetime import timedelta
        
        # Tenant-specific metrics
        tenant_transactions = Transaction.objects.filter(tenant_id=tenant_id)
        tenant_matches = MatchResult.objects.filter(tenant_id=tenant_id)
        tenant_reviews = ReviewQueue.objects.filter(tenant_id=tenant_id)
        
        # Recent activity (last 7 days)
        last_7d = timezone.now() - timedelta(days=7)
        
        recent_transactions = tenant_transactions.filter(
            created_at__gte=last_7d
        ).count()
        
        recent_matches = tenant_matches.filter(
            created_at__gte=last_7d
        ).count()
        
        # Match rate calculation
        total_transactions = tenant_transactions.count()
        matched_transactions = tenant_transactions.filter(status='matched').count()
        match_rate = (matched_transactions / total_transactions * 100) if total_transactions > 0 else 0
        
        # Review queue status
        pending_reviews = tenant_reviews.filter(decision='PENDING').count()
        high_priority_reviews = len([
            item for item in tenant_reviews.filter(decision='PENDING') 
            if item.is_high_priority()
        ])
        
        # AI processing status
        ai_processed = tenant_transactions.filter(ai_processed=True).count()
        ai_processing_rate = (ai_processed / total_transactions * 100) if total_transactions > 0 else 0
        
        tenant_metrics = {
            'tenant_id': str(tenant_id),
            'timestamp': timezone.now().isoformat(),
            'transactions': {
                'total': total_transactions,
                'matched': matched_transactions,
                'unmatched': total_transactions - matched_transactions,
                'match_rate_percent': round(match_rate, 2),
                'recent_7d': recent_transactions
            },
            'matches': {
                'total': tenant_matches.count(),
                'recent_7d': recent_matches,
                'high_confidence': tenant_matches.filter(confidence_score__gte=0.8).count(),
                'low_confidence': tenant_matches.filter(confidence_score__lt=0.6).count()
            },
            'review_queue': {
                'pending': pending_reviews,
                'high_priority': high_priority_reviews,
                'assigned': tenant_reviews.filter(reviewer__isnull=False).count(),
                'unassigned': tenant_reviews.filter(reviewer__isnull=True).count()
            },
            'ai_processing': {
                'processed': ai_processed,
                'processing_rate_percent': round(ai_processing_rate, 2),
                'pending': tenant_transactions.filter(ai_processed=False).count()
            }
        }
        
        return Response(tenant_metrics, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Tenant health check failed: {str(e)}")
        return Response({
            'error': f'Tenant health check failed: {str(e)}',
            'timestamp': timezone.now().isoformat()
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
