"""
Advisory tasks for async processing.

Handles background tasks for AI-driven insights and forecasting.
"""

import asyncio
from celery import shared_task
from django.conf import settings
from django.utils import timezone
from decimal import Decimal
import logging
from datetime import timedelta

logger = logging.getLogger(__name__)


@shared_task
def run_weekly_forecast_task():
    """
    Run weekly forecast task for all active tenants.
    
    This task is scheduled to run weekly via Celery Beat.
    
    Returns:
        dict: Task result with status and processed count
    """
    try:
        from accounts.models import Tenant
        from .models import AdvisoryInsight
        from core.services.ai_client import forecast_tax_sync
        from reconciliation.models import Transaction
        from compliance.models import TaxFiling
        
        logger.info("Starting weekly forecast task for all tenants")
        
        # Get all active tenants
        tenants = Tenant.objects.filter(is_active=True)
        
        if not tenants.exists():
            logger.info("No active tenants found for weekly forecast")
            return {
                'status': 'success',
                'message': 'No active tenants to process',
                'processed_count': 0
            }
        
        total_processed = 0
        results = []
        
        for tenant in tenants:
            try:
                logger.info(f"Processing weekly forecast for tenant {tenant.id}")
                
                # Get recent transactions (last 3 months)
                three_months_ago = timezone.now().date() - timedelta(days=90)
                recent_transactions = Transaction.objects.filter(
                    tenant_id=tenant.id,
                    txn_date__gte=three_months_ago,
                    status='matched'
                ).values(
                    'id', 'amount', 'txn_date', 'source', 'description', 'currency'
                )
                
                # Get recent tax filings
                recent_filings = TaxFiling.objects.filter(
                    tenant_id=tenant.id,
                    period_start__gte=three_months_ago
                ).values(
                    'id', 'liability_amount', 'period_start', 'period_end', 'filing_status'
                )
                
                # Prepare forecast payload
                forecast_payload = {
                    'tenant_id': str(tenant.id),
                    'tenant_name': tenant.name,
                    'historical_data': {
                        'transactions': list(recent_transactions),
                        'tax_filings': list(recent_filings)
                    },
                    'forecast_periods': {
                        'next_quarter': 90,  # days
                        'next_year': 365,    # days
                    },
                    'context': {
                        'country_code': 'US',  # Default, could be from tenant settings
                        'currency': 'USD',     # Default, could be from tenant settings
                        'business_type': 'general'  # Default, could be from tenant settings
                    }
                }
                
                # Call AI forecast service
                try:
                    forecast_result = forecast_tax_sync(forecast_payload)
                    logger.info(f"AI forecast completed for tenant {tenant.id}")
                except Exception as e:
                    logger.error(f"AI forecast failed for tenant {tenant.id}: {str(e)}")
                    results.append({
                        'tenant_id': str(tenant.id),
                        'status': 'error',
                        'message': f'AI forecast failed: {str(e)}',
                        'insights_created': 0
                    })
                    continue
                
                # Process forecast results
                insights_created = 0
                if forecast_result and 'forecasts' in forecast_result:
                    for forecast in forecast_result['forecasts']:
                        try:
                            # Create AdvisoryInsight for each forecast
                            insight = AdvisoryInsight.objects.create(
                                tenant_id=tenant.id,
                                category='FORECAST',
                                recommendation=forecast.get('recommendation', ''),
                                ai_reasoning=forecast.get('reasoning', ''),
                                confidence_score=forecast.get('confidence_score', 0.0),
                                priority=forecast.get('priority', 'MEDIUM'),
                                generated_at=timezone.now(),
                                metadata={
                                    'forecast_type': forecast.get('type', 'tax_forecast'),
                                    'forecast_period': forecast.get('period', 'quarterly'),
                                    'predicted_amount': forecast.get('predicted_amount', 0.0),
                                    'ai_model': forecast.get('model', 'default'),
                                    'source': 'weekly_forecast_task'
                                }
                            )
                            insights_created += 1
                            
                        except Exception as e:
                            logger.error(f"Error creating insight for tenant {tenant.id}: {str(e)}")
                            continue
                
                # Create summary insight if no specific forecasts
                if insights_created == 0 and forecast_result:
                    try:
                        summary_insight = AdvisoryInsight.objects.create(
                            tenant_id=tenant.id,
                            category='FORECAST',
                            recommendation=f"Weekly forecast completed for {tenant.name}",
                            ai_reasoning=forecast_result.get('summary', 'Forecast analysis completed'),
                            confidence_score=forecast_result.get('overall_confidence', 0.8),
                            priority='LOW',
                            generated_at=timezone.now(),
                            metadata={
                                'forecast_type': 'weekly_summary',
                                'source': 'weekly_forecast_task',
                                'raw_result': forecast_result
                            }
                        )
                        insights_created = 1
                        
                    except Exception as e:
                        logger.error(f"Error creating summary insight for tenant {tenant.id}: {str(e)}")
                
                total_processed += insights_created
                results.append({
                    'tenant_id': str(tenant.id),
                    'status': 'success',
                    'message': f'Weekly forecast completed for {tenant.name}',
                    'insights_created': insights_created
                })
                
                logger.info(f"Weekly forecast completed for tenant {tenant.id}. Created {insights_created} insights.")
                
            except Exception as e:
                logger.error(f"Weekly forecast failed for tenant {tenant.id}: {str(e)}")
                results.append({
                    'tenant_id': str(tenant.id),
                    'status': 'error',
                    'message': f'Weekly forecast failed: {str(e)}',
                    'insights_created': 0
                })
        
        logger.info(f"Weekly forecast task completed. Total insights created: {total_processed}")
        
        return {
            'status': 'success',
            'message': f'Weekly forecast completed for {len(tenants)} tenants',
            'total_processed': total_processed,
            'tenant_count': len(tenants),
            'results': results
        }
        
    except Exception as e:
        logger.error(f"Weekly forecast task failed: {str(e)}")
        return {
            'status': 'error',
            'message': f'Weekly forecast task failed: {str(e)}',
            'total_processed': 0
        }


@shared_task
def run_tenant_forecast_task(tenant_id):
    """
    Run forecast task for a specific tenant.
    
    Args:
        tenant_id (str): UUID of the tenant to process
        
    Returns:
        dict: Task result with status and processed count
    """
    try:
        from accounts.models import Tenant
        from .models import AdvisoryInsight
        from core.services.ai_client import forecast_tax_sync
        from reconciliation.models import Transaction
        from compliance.models import TaxFiling
        
        logger.info(f"Starting forecast task for tenant {tenant_id}")
        
        # Get tenant
        try:
            tenant = Tenant.objects.get(id=tenant_id, is_active=True)
        except Tenant.DoesNotExist:
            logger.error(f"Tenant {tenant_id} not found or inactive")
            return {
                'status': 'error',
                'message': f'Tenant {tenant_id} not found or inactive',
                'processed_count': 0
            }
        
        # Get recent transactions (last 6 months)
        six_months_ago = timezone.now().date() - timedelta(days=180)
        recent_transactions = Transaction.objects.filter(
            tenant_id=tenant.id,
            txn_date__gte=six_months_ago,
            status='matched'
        ).values(
            'id', 'amount', 'txn_date', 'source', 'description', 'currency'
        )
        
        # Get recent tax filings
        recent_filings = TaxFiling.objects.filter(
            tenant_id=tenant.id,
            period_start__gte=six_months_ago
        ).values(
            'id', 'liability_amount', 'period_start', 'period_end', 'filing_status'
        )
        
        # Prepare forecast payload
        forecast_payload = {
            'tenant_id': str(tenant.id),
            'tenant_name': tenant.name,
            'historical_data': {
                'transactions': list(recent_transactions),
                'tax_filings': list(recent_filings)
            },
            'forecast_periods': {
                'next_quarter': 90,
                'next_year': 365,
                'next_2_years': 730,
            },
            'context': {
                'country_code': 'US',
                'currency': 'USD',
                'business_type': 'general'
            }
        }
        
        # Call AI forecast service
        try:
            forecast_result = forecast_tax_sync(forecast_payload)
            logger.info(f"AI forecast completed for tenant {tenant.id}")
        except Exception as e:
            logger.error(f"AI forecast failed for tenant {tenant.id}: {str(e)}")
            return {
                'status': 'error',
                'message': f'AI forecast failed: {str(e)}',
                'processed_count': 0
            }
        
        # Process forecast results
        insights_created = 0
        if forecast_result and 'forecasts' in forecast_result:
            for forecast in forecast_result['forecasts']:
                try:
                    insight = AdvisoryInsight.objects.create(
                        tenant_id=tenant.id,
                        category='FORECAST',
                        recommendation=forecast.get('recommendation', ''),
                        ai_reasoning=forecast.get('reasoning', ''),
                        confidence_score=forecast.get('confidence_score', 0.0),
                        priority=forecast.get('priority', 'MEDIUM'),
                        generated_at=timezone.now(),
                        metadata={
                            'forecast_type': forecast.get('type', 'tax_forecast'),
                            'forecast_period': forecast.get('period', 'quarterly'),
                            'predicted_amount': forecast.get('predicted_amount', 0.0),
                            'ai_model': forecast.get('model', 'default'),
                            'source': 'manual_forecast_task'
                        }
                    )
                    insights_created += 1
                    
                except Exception as e:
                    logger.error(f"Error creating insight for tenant {tenant.id}: {str(e)}")
                    continue
        
        logger.info(f"Forecast task completed for tenant {tenant.id}. Created {insights_created} insights.")
        
        return {
            'status': 'success',
            'message': f'Forecast completed for tenant {tenant.name}',
            'processed_count': insights_created,
            'tenant_id': str(tenant.id)
        }
        
    except Exception as e:
        logger.error(f"Forecast task failed for tenant {tenant_id}: {str(e)}")
        return {
            'status': 'error',
            'message': f'Forecast task failed: {str(e)}',
            'processed_count': 0
        }


@shared_task
def cleanup_old_insights(tenant_id=None, days_old=90):
    """
    Clean up old advisory insights.
    
    Args:
        tenant_id (str): UUID of the tenant (optional, if None cleans all tenants)
        days_old (int): Number of days old data to clean up
        
    Returns:
        dict: Task result with cleanup statistics
    """
    try:
        from .models import AdvisoryInsight
        from django.utils import timezone
        from datetime import timedelta
        
        cutoff_date = timezone.now() - timedelta(days=days_old)
        
        # Build filter
        filter_kwargs = {
            'generated_at__lt': cutoff_date,
            'category': 'FORECAST'  # Only clean forecast insights
        }
        
        if tenant_id:
            filter_kwargs['tenant_id'] = tenant_id
        
        # Get old insights
        old_insights = AdvisoryInsight.objects.filter(**filter_kwargs)
        insights_count = old_insights.count()
        
        # Delete old insights
        old_insights.delete()
        
        logger.info(f"Cleanup completed. Removed {insights_count} old insights.")
        
        return {
            'status': 'success',
            'message': f'Cleanup completed for {"tenant " + tenant_id if tenant_id else "all tenants"}',
            'insights_removed': insights_count
        }
        
    except Exception as e:
        logger.error(f"Cleanup task failed: {str(e)}")
        return {
            'status': 'error',
            'message': f'Cleanup failed: {str(e)}',
            'insights_removed': 0
        }


@shared_task
def generate_insight_report(tenant_id):
    """
    Generate comprehensive insight report for a tenant.
    
    Args:
        tenant_id (str): UUID of the tenant
        
    Returns:
        dict: Task result with report statistics
    """
    try:
        from accounts.models import Tenant
        from .models import AdvisoryInsight, AdvisoryReport
        from django.utils import timezone
        from datetime import timedelta
        
        logger.info(f"Generating insight report for tenant {tenant_id}")
        
        # Get tenant
        try:
            tenant = Tenant.objects.get(id=tenant_id, is_active=True)
        except Tenant.DoesNotExist:
            logger.error(f"Tenant {tenant_id} not found or inactive")
            return {
                'status': 'error',
                'message': f'Tenant {tenant_id} not found or inactive',
                'report_id': None
            }
        
        # Get recent insights (last 30 days)
        thirty_days_ago = timezone.now() - timedelta(days=30)
        recent_insights = AdvisoryInsight.objects.filter(
            tenant_id=tenant.id,
            generated_at__gte=thirty_days_ago
        )
        
        # Create advisory report
        report = AdvisoryReport.objects.create(
            tenant_id=tenant.id,
            title=f"Weekly Insight Report - {timezone.now().strftime('%Y-%m-%d')}",
            description="Automated insight report generated from AI analysis",
            report_type='WEEKLY',
            status='GENERATED',
            generated_at=timezone.now(),
            metadata={
                'insight_count': recent_insights.count(),
                'forecast_insights': recent_insights.filter(category='FORECAST').count(),
                'cashflow_insights': recent_insights.filter(category='CASHFLOW').count(),
                'tax_optimization_insights': recent_insights.filter(category='TAX_OPTIMIZATION').count(),
                'generated_by': 'weekly_forecast_task'
            }
        )
        
        # Associate insights with report
        recent_insights.update(advisory_report=report)
        
        logger.info(f"Insight report generated for tenant {tenant.id}. Report ID: {report.id}")
        
        return {
            'status': 'success',
            'message': f'Insight report generated for tenant {tenant.name}',
            'report_id': str(report.id),
            'insight_count': recent_insights.count()
        }
        
    except Exception as e:
        logger.error(f"Insight report generation failed for tenant {tenant_id}: {str(e)}")
        return {
            'status': 'error',
            'message': f'Insight report generation failed: {str(e)}',
            'report_id': None
        }
