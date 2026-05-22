from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import datetime, timedelta
from admin_management.models import TenantSubscription, UsageAnalytics
from admin_management.usage_analytics_service import UsageAnalyticsService
import random


class Command(BaseCommand):
    help = 'Generate sample usage analytics data'

    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=30,
            help='Number of days to generate data for (default: 30)'
        )
        parser.add_argument(
            '--tenants',
            type=int,
            default=5,
            help='Number of tenants to generate data for (default: 5)'
        )

    def handle(self, *args, **options):
        """Generate sample usage analytics data"""
        
        days = options['days']
        num_tenants = options['tenants']
        
        # Get tenants with active subscriptions
        tenant_subscriptions = TenantSubscription.objects.filter(
            status='active'
        ).select_related('tenant')[:num_tenants]
        
        if not tenant_subscriptions.exists():
            self.stdout.write(
                self.style.WARNING('No active tenant subscriptions found. Please create some first.')
            )
            return
        
        analytics_service = UsageAnalyticsService()
        
        # Generate data for each tenant
        for subscription in tenant_subscriptions:
            tenant = subscription.tenant
            plan = subscription.plan
            
            self.stdout.write(f'Generating data for tenant: {tenant.name}')
            
            # Generate data for each day
            for day_offset in range(days):
                date = timezone.now() - timedelta(days=day_offset)
                
                # Skip weekends for some tenants (randomly)
                if date.weekday() >= 5 and random.choice([True, False]):
                    continue
                
                # Generate transactions
                if plan.max_transactions_per_month > 0:
                    transaction_count = random.randint(10, min(100, plan.max_transactions_per_month // days))
                    analytics_service.track_usage(
                        tenant=tenant,
                        resource_type='transactions',
                        count=transaction_count,
                        metadata={'generated': True, 'date': date.isoformat()}
                    )
                
                # Generate AI runs
                if plan.max_ai_runs_per_month > 0:
                    ai_runs_count = random.randint(1, min(20, plan.max_ai_runs_per_month // days))
                    analytics_service.track_usage(
                        tenant=tenant,
                        resource_type='ai_runs',
                        count=ai_runs_count,
                        metadata={'generated': True, 'date': date.isoformat()}
                    )
                
                # Generate reports
                if plan.max_reports_per_month > 0:
                    reports_count = random.randint(1, min(5, plan.max_reports_per_month // days))
                    analytics_service.track_usage(
                        tenant=tenant,
                        resource_type='reports',
                        count=reports_count,
                        metadata={'generated': True, 'date': date.isoformat()}
                    )
                
                # Generate API calls
                api_calls_count = random.randint(50, 200)
                analytics_service.track_usage(
                    tenant=tenant,
                    resource_type='api_calls',
                    count=api_calls_count,
                    metadata={'generated': True, 'date': date.isoformat()}
                )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully generated usage analytics data for {len(tenant_subscriptions)} tenants '
                f'over {days} days'
            )
        )
