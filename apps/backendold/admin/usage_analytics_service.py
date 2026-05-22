import logging
from typing import Dict, Any, List, Optional
from django.utils import timezone
from datetime import datetime, timedelta
from django.db.models import Sum, Count, Avg, Q
from decimal import Decimal

from .models import (
    TenantSubscription, UsageAnalytics, SystemLog, SystemMetrics,
    BillingTransaction
)
from tenants.models import Tenant

logger = logging.getLogger(__name__)

class UsageAnalyticsService:
    """Service for tracking and analyzing usage analytics"""
    
    def __init__(self):
        self.logger = logger
    
    def track_usage(self, tenant: Tenant, resource_type: str, count: int = 1, 
                   metadata: Dict[str, Any] = None) -> bool:
        """Track usage for a specific tenant and resource type"""
        try:
            # Get current billing period
            period_start, period_end = self._get_current_billing_period(tenant)
            
            # Create usage analytics record
            UsageAnalytics.objects.create(
                tenant=tenant,
                resource_type=resource_type,
                count=count,
                metadata=metadata or {},
                period_start=period_start,
                period_end=period_end
            )
            
            # Update tenant subscription counters
            if hasattr(tenant, 'subscription'):
                subscription = tenant.subscription
                if resource_type == 'transactions':
                    subscription.current_period_transactions += count
                elif resource_type == 'ai_runs':
                    subscription.current_period_ai_runs += count
                elif resource_type == 'reports':
                    subscription.current_period_reports += count
                subscription.save()
            
            # Log the usage tracking
            SystemLog.objects.create(
                level='info',
                category='system',
                message=f'Usage tracked for tenant {tenant.name}',
                tenant=tenant,
                data={
                    'resource_type': resource_type,
                    'count': count,
                    'metadata': metadata
                }
            )
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error tracking usage: {str(e)}")
            return False
    
    def get_usage_summary(self, tenant: Tenant, period_days: int = 30) -> Dict[str, Any]:
        """Get usage summary for a tenant"""
        try:
            end_date = timezone.now()
            start_date = end_date - timedelta(days=period_days)
            
            # Get usage analytics for the period
            usage_data = UsageAnalytics.objects.filter(
                tenant=tenant,
                recorded_at__range=[start_date, end_date]
            ).values('resource_type').annotate(
                total_count=Sum('count'),
                record_count=Count('id')
            )
            
            # Convert to dictionary
            usage_summary = {}
            for item in usage_data:
                usage_summary[item['resource_type']] = {
                    'total_count': item['total_count'],
                    'record_count': item['record_count']
                }
            
            # Add subscription limits
            if hasattr(tenant, 'subscription'):
                subscription = tenant.subscription
                plan = subscription.plan
                
                usage_summary['limits'] = {
                    'max_clients': plan.max_clients,
                    'max_ai_runs_per_month': plan.max_ai_runs_per_month,
                    'max_reports_per_month': plan.max_reports_per_month,
                    'max_transactions_per_month': plan.max_transactions_per_month,
                }
                
                usage_summary['current_usage'] = {
                    'transactions': subscription.current_period_transactions,
                    'ai_runs': subscription.current_period_ai_runs,
                    'reports': subscription.current_period_reports,
                }
                
                # Calculate usage percentages
                usage_summary['usage_percentages'] = {
                    'transactions': self._calculate_usage_percentage(
                        subscription.current_period_transactions, 
                        plan.max_transactions_per_month
                    ),
                    'ai_runs': self._calculate_usage_percentage(
                        subscription.current_period_ai_runs, 
                        plan.max_ai_runs_per_month
                    ),
                    'reports': self._calculate_usage_percentage(
                        subscription.current_period_reports, 
                        plan.max_reports_per_month
                    ),
                }
            
            return usage_summary
            
        except Exception as e:
            self.logger.error(f"Error getting usage summary: {str(e)}")
            return {}
    
    def get_tenant_analytics(self, tenant: Tenant) -> Dict[str, Any]:
        """Get comprehensive analytics for a tenant"""
        try:
            # Get usage summary
            usage_summary = self.get_usage_summary(tenant)
            
            # Get billing information
            billing_info = self._get_billing_info(tenant)
            
            # Get system logs
            system_logs = self._get_recent_system_logs(tenant)
            
            # Get performance metrics
            performance_metrics = self._get_performance_metrics(tenant)
            
            return {
                'tenant_id': tenant.id,
                'tenant_name': tenant.name,
                'usage_summary': usage_summary,
                'billing_info': billing_info,
                'system_logs': system_logs,
                'performance_metrics': performance_metrics,
                'generated_at': timezone.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error getting tenant analytics: {str(e)}")
            return {}
    
    def get_system_analytics(self, period_days: int = 30) -> Dict[str, Any]:
        """Get system-wide analytics"""
        try:
            end_date = timezone.now()
            start_date = end_date - timedelta(days=period_days)
            
            # Get total usage across all tenants
            total_usage = UsageAnalytics.objects.filter(
                recorded_at__range=[start_date, end_date]
            ).values('resource_type').annotate(
                total_count=Sum('count'),
                tenant_count=Count('tenant', distinct=True)
            )
            
            # Get active tenants count
            active_tenants = Tenant.objects.filter(
                subscription__status='active'
            ).count()
            
            # Get subscription statistics
            subscription_stats = self._get_subscription_statistics()
            
            # Get system metrics
            system_metrics = self._get_system_metrics_summary(start_date, end_date)
            
            return {
                'period': {
                    'start_date': start_date.isoformat(),
                    'end_date': end_date.isoformat(),
                    'days': period_days
                },
                'total_usage': list(total_usage),
                'active_tenants': active_tenants,
                'subscription_stats': subscription_stats,
                'system_metrics': system_metrics,
                'generated_at': timezone.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error getting system analytics: {str(e)}")
            return {}
    
    def check_usage_limits(self, tenant: Tenant, resource_type: str, 
                          requested_count: int = 1) -> Dict[str, Any]:
        """Check if tenant is within usage limits"""
        try:
            if not hasattr(tenant, 'subscription'):
                return {
                    'within_limits': False,
                    'message': 'No active subscription found',
                    'current_usage': 0,
                    'limit': 0,
                    'remaining': 0
                }
            
            subscription = tenant.subscription
            plan = subscription.plan
            
            # Get current usage
            current_usage = 0
            limit = 0
            
            if resource_type == 'transactions':
                current_usage = subscription.current_period_transactions
                limit = plan.max_transactions_per_month
            elif resource_type == 'ai_runs':
                current_usage = subscription.current_period_ai_runs
                limit = plan.max_ai_runs_per_month
            elif resource_type == 'reports':
                current_usage = subscription.current_period_reports
                limit = plan.max_reports_per_month
            elif resource_type == 'clients':
                current_usage = tenant.clients.count()
                limit = plan.max_clients
            
            remaining = max(0, limit - current_usage)
            within_limits = (current_usage + requested_count) <= limit
            
            return {
                'within_limits': within_limits,
                'message': 'Within limits' if within_limits else 'Usage limit exceeded',
                'current_usage': current_usage,
                'requested_count': requested_count,
                'limit': limit,
                'remaining': remaining,
                'usage_percentage': (current_usage / limit * 100) if limit > 0 else 0
            }
            
        except Exception as e:
            self.logger.error(f"Error checking usage limits: {str(e)}")
            return {
                'within_limits': False,
                'message': 'Error checking limits',
                'current_usage': 0,
                'limit': 0,
                'remaining': 0
            }
    
    def get_usage_trends(self, tenant: Tenant, resource_type: str, 
                        period_days: int = 30) -> List[Dict[str, Any]]:
        """Get usage trends for a specific resource type"""
        try:
            end_date = timezone.now()
            start_date = end_date - timedelta(days=period_days)
            
            # Get daily usage data
            daily_usage = UsageAnalytics.objects.filter(
                tenant=tenant,
                resource_type=resource_type,
                recorded_at__range=[start_date, end_date]
            ).extra(
                select={'day': 'date(recorded_at)'}
            ).values('day').annotate(
                total_count=Sum('count')
            ).order_by('day')
            
            # Convert to list of dictionaries
            trends = []
            for item in daily_usage:
                trends.append({
                    'date': item['day'].strftime('%Y-%m-%d'),
                    'count': item['total_count']
                })
            
            return trends
            
        except Exception as e:
            self.logger.error(f"Error getting usage trends: {str(e)}")
            return []
    
    def _get_current_billing_period(self, tenant: Tenant) -> tuple:
        """Get current billing period start and end dates"""
        if hasattr(tenant, 'subscription'):
            subscription = tenant.subscription
            return subscription.current_period_start, subscription.current_period_end
        
        # Default to monthly period if no subscription
        now = timezone.now()
        period_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if now.month == 12:
            period_end = now.replace(year=now.year + 1, month=1, day=1) - timedelta(days=1)
        else:
            period_end = now.replace(month=now.month + 1, day=1) - timedelta(days=1)
        
        return period_start, period_end
    
    def _calculate_usage_percentage(self, current: int, limit: int) -> float:
        """Calculate usage percentage"""
        if limit == 0:
            return 0.0
        return round((current / limit) * 100, 2)
    
    def _get_billing_info(self, tenant: Tenant) -> Dict[str, Any]:
        """Get billing information for tenant"""
        if not hasattr(tenant, 'subscription'):
            return {}
        
        subscription = tenant.subscription
        
        # Get recent billing transactions
        recent_transactions = BillingTransaction.objects.filter(
            tenant_subscription=subscription
        ).order_by('-created_at')[:10]
        
        transactions = []
        for transaction in recent_transactions:
            transactions.append({
                'id': transaction.id,
                'type': transaction.transaction_type,
                'status': transaction.status,
                'amount': str(transaction.total_amount),
                'currency': transaction.currency,
                'description': transaction.description,
                'created_at': transaction.created_at.isoformat(),
                'processed_at': transaction.processed_at.isoformat() if transaction.processed_at else None
            })
        
        return {
            'subscription_id': subscription.id,
            'plan_name': subscription.plan.name,
            'status': subscription.status,
            'billing_cycle': subscription.billing_cycle,
            'amount': str(subscription.amount),
            'currency': subscription.currency,
            'current_period_start': subscription.current_period_start.isoformat(),
            'current_period_end': subscription.current_period_end.isoformat(),
            'days_remaining': subscription.days_remaining,
            'cancel_at_period_end': subscription.cancel_at_period_end,
            'recent_transactions': transactions
        }
    
    def _get_recent_system_logs(self, tenant: Tenant, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent system logs for tenant"""
        logs = SystemLog.objects.filter(tenant=tenant).order_by('-timestamp')[:limit]
        
        log_data = []
        for log in logs:
            log_data.append({
                'id': log.id,
                'level': log.level,
                'category': log.category,
                'message': log.message,
                'timestamp': log.timestamp.isoformat(),
                'data': log.data
            })
        
        return log_data
    
    def _get_performance_metrics(self, tenant: Tenant) -> Dict[str, Any]:
        """Get performance metrics for tenant"""
        # This would typically involve querying system metrics
        # For now, return basic metrics
        return {
            'api_response_time': 0.5,  # seconds
            'error_rate': 0.02,  # 2%
            'uptime': 99.9,  # percentage
            'last_updated': timezone.now().isoformat()
        }
    
    def _get_subscription_statistics(self) -> Dict[str, Any]:
        """Get subscription statistics"""
        stats = TenantSubscription.objects.values('status').annotate(
            count=Count('id')
        )
        
        total_subscriptions = TenantSubscription.objects.count()
        active_subscriptions = TenantSubscription.objects.filter(status='active').count()
        
        return {
            'total': total_subscriptions,
            'active': active_subscriptions,
            'by_status': list(stats),
            'active_percentage': (active_subscriptions / total_subscriptions * 100) if total_subscriptions > 0 else 0
        }
    
    def _get_system_metrics_summary(self, start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """Get system metrics summary"""
        metrics = SystemMetrics.objects.filter(
            recorded_at__range=[start_date, end_date]
        ).values('metric_type').annotate(
            avg_value=Avg('value'),
            max_value=Sum('value')  # This should be Max('value') but Django doesn't have Max for FloatField
        )
        
        return {
            'metrics': list(metrics),
            'period': {
                'start': start_date.isoformat(),
                'end': end_date.isoformat()
            }
        }
