"""
Periodic tasks for Celery Beat scheduler.

Defines scheduled tasks for AI forecasting, cleanup, and maintenance.
"""

from celery import shared_task
from celery.schedules import crontab
from django.utils import timezone
from datetime import timedelta
import logging

logger = logging.getLogger(__name__)


@shared_task
def weekly_ai_forecast_task():
    """
    Weekly task to generate AI forecasts for all active tenants.
    
    Runs every Monday at 9 AM to provide weekly financial forecasts.
    """
    logger.info("Starting weekly AI forecast task")
    
    # Import models inside the function to avoid circular imports
    from accounts.models import Tenant
    from reconciliation.models import Transaction
    from advisory.models import AdvisoryInsight
    from core.services.ai_client import forecast_sync
    
    active_tenants = Tenant.objects.filter(is_active=True)
    total_forecasts = 0
    
    for tenant in active_tenants:
        try:
            # Get recent transactions for forecasting
            recent_transactions = Transaction.objects.filter(
                tenant_id=tenant.id,
                txn_date__gte=timezone.now().date() - timedelta(days=90)
            ).values(
                'amount', 'txn_date', 'source', 'status'
            )
            
            if not recent_transactions:
                logger.info(f"No transactions found for tenant {tenant.name}")
                continue
            
            # Prepare forecast data
            forecast_data = {
                'transactions': list(recent_transactions),
                'forecast_period': 30,  # 30 days ahead
                'tenant_id': str(tenant.id)
            }
            
            # Call AI Engine for forecasting
            result = forecast_sync(forecast_data)
            
            if result and result.get('status') == 'SUCCESS':
                # Create advisory insight
                AdvisoryInsight.objects.create(
                    tenant_id=tenant.id,
                    category='FORECAST',
                    title='Weekly Financial Forecast',
                    recommendation=result.get('result', {}).get('summary', ''),
                    ai_reasoning=result.get('reasoning', ''),
                    ai_confidence=result.get('confidence_score', 0.0),
                    priority='MEDIUM',
                    status='ACTIVE'
                )
                
                total_forecasts += 1
                logger.info(f"Generated forecast for tenant {tenant.name}")
            else:
                logger.warning(f"Failed to generate forecast for tenant {tenant.name}")
                
        except Exception as e:
            logger.error(f"Error generating forecast for tenant {tenant.name}: {str(e)}")
    
    logger.info(f"Weekly AI forecast task completed. Generated {total_forecasts} forecasts.")
    return f"Generated {total_forecasts} forecasts"


@shared_task
def daily_reconciliation_cleanup_task():
    """
    Daily task to clean up old reconciliation data and process pending matches.
    
    Runs every day at 2 AM to maintain data hygiene.
    """
    logger.info("Starting daily reconciliation cleanup task")
    
    # Import models inside the function to avoid circular imports
    from audit_trail.models import AuditLog
    from reconciliation.models import MatchResult, ReviewQueue
    
    # Clean up old audit logs (older than 1 year)
    cutoff_date = timezone.now() - timedelta(days=365)
    old_audit_logs = AuditLog.objects.filter(created_at__lt=cutoff_date)
    deleted_audit_count = old_audit_logs.count()
    old_audit_logs.delete()
    
    # Clean up old review queue items (older than 30 days and resolved)
    old_review_items = ReviewQueue.objects.filter(
        created_at__lt=timezone.now() - timedelta(days=30),
        decision__in=['APPROVE', 'REJECT']
    )
    deleted_review_count = old_review_items.count()
    old_review_items.delete()
    
    # Process low-confidence matches that need review
    low_confidence_matches = MatchResult.objects.filter(
        confidence_score__lt=0.6,
        status='REVIEW'
    ).exclude(
        id__in=ReviewQueue.objects.values_list('match_id', flat=True)
    )
    
    review_items_created = 0
    for match in low_confidence_matches:
        ReviewQueue.objects.create(
            tenant_id=match.tenant_id,
            match=match,
            decision='PENDING'
        )
        review_items_created += 1
    
    logger.info(f"Daily cleanup completed. Deleted {deleted_audit_count} audit logs, "
                f"{deleted_review_count} old review items, created {review_items_created} new review items.")
    
    return {
        'deleted_audit_logs': deleted_audit_count,
        'deleted_review_items': deleted_review_count,
        'new_review_items': review_items_created
    }


@shared_task
def hourly_ai_health_check_task():
    """
    Hourly task to check AI Engine health and log any issues.
    
    Runs every hour to monitor AI service availability.
    """
    logger.info("Starting hourly AI health check")
    
    try:
        from core.services.ai_client import check_ai_engine_health_sync
        
        health_result = check_ai_engine_health_sync()
        
        if health_result.get('status') == 'healthy':
            logger.info("AI Engine health check passed")
            return "AI Engine is healthy"
        else:
            logger.warning(f"AI Engine health check failed: {health_result.get('message', 'Unknown error')}")
            return f"AI Engine health check failed: {health_result.get('message', 'Unknown error')}"
            
    except Exception as e:
        logger.error(f"AI Engine health check error: {str(e)}")
        return f"AI Engine health check error: {str(e)}"


@shared_task
def monthly_tenant_analytics_task():
    """
    Monthly task to generate analytics and insights for each tenant.
    
    Runs on the 1st of every month at 6 AM.
    """
    logger.info("Starting monthly tenant analytics task")
    
    # Import models inside the function to avoid circular imports
    from accounts.models import Tenant
    from reconciliation.models import Transaction, MatchResult
    from advisory.models import AdvisoryInsight
    
    active_tenants = Tenant.objects.filter(is_active=True)
    total_analytics = 0
    
    for tenant in active_tenants:
        try:
            # Get transaction statistics
            total_transactions = Transaction.objects.filter(tenant_id=tenant.id).count()
            matched_transactions = Transaction.objects.filter(
                tenant_id=tenant.id,
                status='matched'
            ).count()
            
            # Get match statistics
            total_matches = MatchResult.objects.filter(tenant_id=tenant.id).count()
            high_confidence_matches = MatchResult.objects.filter(
                tenant_id=tenant.id,
                confidence_score__gte=0.8
            ).count()
            
            # Calculate match rate
            match_rate = (matched_transactions / total_transactions * 100) if total_transactions > 0 else 0
            
            # Create analytics insight
            AdvisoryInsight.objects.create(
                tenant_id=tenant.id,
                category='ANALYTICS',
                title='Monthly Reconciliation Analytics',
                recommendation=f"Your match rate is {match_rate:.1f}%. "
                             f"Consider reviewing {total_matches - high_confidence_matches} low-confidence matches.",
                ai_reasoning=f"Based on {total_transactions} transactions and {total_matches} matches.",
                ai_confidence=0.9,
                priority='LOW',
                status='ACTIVE'
            )
            
            total_analytics += 1
            logger.info(f"Generated analytics for tenant {tenant.name}")
            
        except Exception as e:
            logger.error(f"Error generating analytics for tenant {tenant.name}: {str(e)}")
    
    logger.info(f"Monthly analytics task completed. Generated {total_analytics} analytics reports.")
    return f"Generated {total_analytics} analytics reports"


# Celery Beat schedule configuration
CELERY_BEAT_SCHEDULE = {
    'weekly-ai-forecast': {
        'task': 'core.periodic_tasks.weekly_ai_forecast_task',
        'schedule': crontab(hour=9, minute=0, day_of_week=1),  # Monday 9 AM
    },
    'daily-reconciliation-cleanup': {
        'task': 'core.periodic_tasks.daily_reconciliation_cleanup_task',
        'schedule': crontab(hour=2, minute=0),  # Daily 2 AM
    },
    'hourly-ai-health-check': {
        'task': 'core.periodic_tasks.hourly_ai_health_check_task',
        'schedule': crontab(minute=0),  # Every hour
    },
    'monthly-tenant-analytics': {
        'task': 'core.periodic_tasks.monthly_tenant_analytics_task',
        'schedule': crontab(hour=6, minute=0, day_of_month=1),  # 1st of month 6 AM
    },
    'advisory-credit-check': {
        'task': 'core.tasks.advisory_credit_check',
        'schedule': crontab(hour=9, minute=0, day_of_week=1),  # Every Monday at 09:00 UTC (after advisory refresh)
    },
}
