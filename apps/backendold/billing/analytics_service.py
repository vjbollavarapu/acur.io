import logging
from django.utils import timezone
from datetime import timedelta, datetime
from decimal import Decimal
from typing import Dict, Any, List, Optional
from django.db.models import Sum, Count, Avg, Q

from .models import (
    TenantSubscription, BillingTransaction, Commission, 
    UsageMetrics, SystemAnalytics
)
from tenants.models import Tenant

logger = logging.getLogger(__name__)


class AnalyticsService:
    """Service for analytics and reporting"""
    
    def __init__(self):
        pass
    
    def track_usage_metric(self, tenant, metric_type: str, value: float, 
                          unit: str = 'count', period_start: datetime = None, 
                          period_end: datetime = None, metadata: Dict = None) -> bool:
        """Track usage metrics for a tenant"""
        try:
            if not period_start:
                period_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
            if not period_end:
                period_end = period_start + timedelta(days=1)
            
            usage_metric, created = UsageMetrics.objects.get_or_create(
                tenant=tenant,
                metric_type=metric_type,
                period_start=period_start,
                period_end=period_end,
                defaults={
                    'value': Decimal(str(value)),
                    'unit': unit,
                    'metadata': metadata or {}
                }
            )
            
            if not created:
                usage_metric.value += Decimal(str(value))
                if metadata:
                    usage_metric.metadata.update(metadata)
                usage_metric.save()
            
            logger.info(f"Tracked usage metric {metric_type} for tenant {tenant.name}: {value}")
            return True
            
        except Exception as e:
            logger.error(f"Error tracking usage metric: {str(e)}")
            return False
    
    def track_system_analytics(self, analytics_type: str, event_name: str, 
                              event_data: Dict = None, tenant=None, user=None,
                              ip_address: str = None, user_agent: str = None,
                              session_id: str = None) -> bool:
        """Track system analytics events"""
        try:
            SystemAnalytics.objects.create(
                analytics_type=analytics_type,
                event_name=event_name,
                event_data=event_data or {},
                tenant=tenant,
                user=user,
                ip_address=ip_address,
                user_agent=user_agent,
                session_id=session_id
            )
            
            logger.info(f"Tracked analytics event {analytics_type}: {event_name}")
            return True
            
        except Exception as e:
            logger.error(f"Error tracking system analytics: {str(e)}")
            return False
    
    def get_tenant_usage_summary(self, tenant, days: int = 30) -> Dict[str, Any]:
        """Get usage summary for a tenant"""
        try:
            end_date = timezone.now()
            start_date = end_date - timedelta(days=days)
            
            # Get usage metrics for the period
            usage_metrics = UsageMetrics.objects.filter(
                tenant=tenant,
                period_start__gte=start_date,
                period_end__lte=end_date
            )
            
            # Aggregate by metric type
            summary = {}
            for metric in usage_metrics:
                metric_type = metric.metric_type
                if metric_type not in summary:
                    summary[metric_type] = {
                        'total': Decimal('0'),
                        'unit': metric.unit,
                        'records': 0
                    }
                
                summary[metric_type]['total'] += metric.value
                summary[metric_type]['records'] += 1
            
            # Get subscription details
            subscription = TenantSubscription.objects.filter(tenant=tenant).first()
            plan = subscription.plan if subscription else None
            
            # Calculate usage percentages
            usage_percentages = {}
            if plan:
                for metric_type, data in summary.items():
                    limit = self._get_plan_limit(plan, metric_type)
                    if limit and limit > 0:
                        usage_percentages[metric_type] = (data['total'] / limit) * 100
            
            return {
                'tenant_id': tenant.id,
                'tenant_name': tenant.name,
                'period_days': days,
                'usage_summary': summary,
                'usage_percentages': usage_percentages,
                'plan': {
                    'name': plan.name if plan else None,
                    'type': plan.plan_type if plan else None,
                },
                'subscription_status': subscription.status if subscription else None,
            }
            
        except Exception as e:
            logger.error(f"Error getting tenant usage summary: {str(e)}")
            return {}
    
    def get_revenue_analytics(self, start_date: datetime = None, end_date: datetime = None) -> Dict[str, Any]:
        """Get revenue analytics"""
        try:
            if not start_date:
                start_date = timezone.now() - timedelta(days=365)
            if not end_date:
                end_date = timezone.now()
            
            # Total revenue
            total_revenue = BillingTransaction.objects.filter(
                status='completed',
                transaction_date__gte=start_date,
                transaction_date__lte=end_date
            ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
            
            # Monthly recurring revenue
            active_subscriptions = TenantSubscription.objects.filter(status='active')
            mrr = sum(sub.plan.base_price for sub in active_subscriptions)
            
            # Revenue by transaction type
            revenue_by_type = {}
            for transaction_type, _ in BillingTransaction.TRANSACTION_TYPES:
                revenue = BillingTransaction.objects.filter(
                    transaction_type=transaction_type,
                    status='completed',
                    transaction_date__gte=start_date,
                    transaction_date__lte=end_date
                ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
                revenue_by_type[transaction_type] = revenue
            
            # Revenue trends (monthly)
            monthly_revenue = self._get_monthly_revenue_trends(start_date, end_date)
            
            # Top customers by revenue
            top_customers = BillingTransaction.objects.filter(
                status='completed',
                transaction_date__gte=start_date,
                transaction_date__lte=end_date
            ).values('tenant__name').annotate(
                total_revenue=Sum('amount')
            ).order_by('-total_revenue')[:10]
            
            return {
                'total_revenue': total_revenue,
                'monthly_recurring_revenue': mrr,
                'revenue_by_type': revenue_by_type,
                'monthly_trends': monthly_revenue,
                'top_customers': list(top_customers),
                'period': {
                    'start_date': start_date,
                    'end_date': end_date,
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting revenue analytics: {str(e)}")
            return {}
    
    def get_commission_analytics(self, partner_tenant=None, start_date: datetime = None, 
                               end_date: datetime = None) -> Dict[str, Any]:
        """Get commission analytics"""
        try:
            if not start_date:
                start_date = timezone.now() - timedelta(days=365)
            if not end_date:
                end_date = timezone.now()
            
            # Base query
            commission_query = Commission.objects.filter(
                earned_date__gte=start_date,
                earned_date__lte=end_date
            )
            
            if partner_tenant:
                commission_query = commission_query.filter(partner_tenant=partner_tenant)
            
            # Total commissions
            total_commissions = commission_query.aggregate(
                total=Sum('amount')
            )['total'] or Decimal('0')
            
            # Commissions by status
            commissions_by_status = {}
            for status, _ in Commission.STATUS_CHOICES:
                amount = commission_query.filter(status=status).aggregate(
                    total=Sum('amount')
                )['total'] or Decimal('0')
                commissions_by_status[status] = amount
            
            # Commissions by type
            commissions_by_type = {}
            for commission_type, _ in Commission.COMMISSION_TYPES:
                amount = commission_query.filter(commission_type=commission_type).aggregate(
                    total=Sum('amount')
                )['total'] or Decimal('0')
                commissions_by_type[commission_type] = amount
            
            # Top performing partners
            if not partner_tenant:
                top_partners = commission_query.values('partner_tenant__name').annotate(
                    total_commissions=Sum('amount'),
                    client_count=Count('client_tenant', distinct=True)
                ).order_by('-total_commissions')[:10]
            else:
                top_partners = []
            
            # Monthly trends
            monthly_commissions = self._get_monthly_commission_trends(
                commission_query, start_date, end_date
            )
            
            return {
                'total_commissions': total_commissions,
                'commissions_by_status': commissions_by_status,
                'commissions_by_type': commissions_by_type,
                'monthly_trends': monthly_commissions,
                'top_partners': list(top_partners),
                'period': {
                    'start_date': start_date,
                    'end_date': end_date,
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting commission analytics: {str(e)}")
            return {}
    
    def get_system_analytics(self, analytics_type: str = None, start_date: datetime = None,
                           end_date: datetime = None) -> Dict[str, Any]:
        """Get system analytics"""
        try:
            if not start_date:
                start_date = timezone.now() - timedelta(days=30)
            if not end_date:
                end_date = timezone.now()
            
            # Base query
            analytics_query = SystemAnalytics.objects.filter(
                timestamp__gte=start_date,
                timestamp__lte=end_date
            )
            
            if analytics_type:
                analytics_query = analytics_query.filter(analytics_type=analytics_type)
            
            # Event counts by type
            event_counts = analytics_query.values('analytics_type').annotate(
                count=Count('id')
            ).order_by('-count')
            
            # Top events
            top_events = analytics_query.values('event_name').annotate(
                count=Count('id')
            ).order_by('-count')[:20]
            
            # User activity
            user_activity = analytics_query.filter(
                analytics_type='user_activity'
            ).values('user__email').annotate(
                activity_count=Count('id')
            ).order_by('-activity_count')[:10]
            
            # Tenant activity
            tenant_activity = analytics_query.filter(
                tenant__isnull=False
            ).values('tenant__name').annotate(
                activity_count=Count('id')
            ).order_by('-activity_count')[:10]
            
            # Hourly distribution
            hourly_distribution = self._get_hourly_distribution(analytics_query)
            
            return {
                'event_counts': list(event_counts),
                'top_events': list(top_events),
                'user_activity': list(user_activity),
                'tenant_activity': list(tenant_activity),
                'hourly_distribution': hourly_distribution,
                'total_events': analytics_query.count(),
                'period': {
                    'start_date': start_date,
                    'end_date': end_date,
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting system analytics: {str(e)}")
            return {}
    
    def _get_plan_limit(self, plan, metric_type: str) -> Optional[int]:
        """Get plan limit for a specific metric type"""
        limits = {
            'api_calls': plan.max_api_calls,
            'reports_generated': plan.max_reports_per_month,
            'storage_used': plan.max_data_storage_gb,
            'users_active': plan.max_users,
            'integrations_synced': plan.max_integrations,
        }
        return limits.get(metric_type)
    
    def _get_monthly_revenue_trends(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Get monthly revenue trends"""
        monthly_data = []
        current_date = start_date.replace(day=1)
        
        while current_date <= end_date:
            month_start = current_date
            month_end = (current_date + timedelta(days=32)).replace(day=1) - timedelta(days=1)
            
            revenue = BillingTransaction.objects.filter(
                status='completed',
                transaction_date__gte=month_start,
                transaction_date__lte=month_end
            ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
            
            monthly_data.append({
                'month': current_date.strftime('%Y-%m'),
                'revenue': revenue,
            })
            
            # Move to next month
            if current_date.month == 12:
                current_date = current_date.replace(year=current_date.year + 1, month=1)
            else:
                current_date = current_date.replace(month=current_date.month + 1)
        
        return monthly_data
    
    def _get_monthly_commission_trends(self, commission_query, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Get monthly commission trends"""
        monthly_data = []
        current_date = start_date.replace(day=1)
        
        while current_date <= end_date:
            month_start = current_date
            month_end = (current_date + timedelta(days=32)).replace(day=1) - timedelta(days=1)
            
            commissions = commission_query.filter(
                earned_date__gte=month_start,
                earned_date__lte=month_end
            ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
            
            monthly_data.append({
                'month': current_date.strftime('%Y-%m'),
                'commissions': commissions,
            })
            
            # Move to next month
            if current_date.month == 12:
                current_date = current_date.replace(year=current_date.year + 1, month=1)
            else:
                current_date = current_date.replace(month=current_date.month + 1)
        
        return monthly_data
    
    def _get_hourly_distribution(self, analytics_query) -> List[Dict]:
        """Get hourly distribution of events"""
        hourly_data = []
        
        for hour in range(24):
            count = analytics_query.filter(
                timestamp__hour=hour
            ).count()
            
            hourly_data.append({
                'hour': hour,
                'count': count,
            })
        
        return hourly_data
