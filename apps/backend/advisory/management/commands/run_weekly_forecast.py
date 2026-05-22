"""
Django management command to run weekly forecast task.

Usage:
    python manage.py run_weekly_forecast
    python manage.py run_weekly_forecast --tenant-id <uuid>
"""

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from advisory.tasks import run_weekly_forecast_task, run_tenant_forecast_task
from accounts.models import Tenant


class Command(BaseCommand):
    help = 'Run weekly forecast task for all tenants or a specific tenant'

    def add_arguments(self, parser):
        parser.add_argument(
            '--tenant-id',
            type=str,
            help='UUID of specific tenant to process (optional)',
        )
        parser.add_argument(
            '--async',
            action='store_true',
            help='Run task asynchronously using Celery',
        )

    def handle(self, *args, **options):
        tenant_id = options.get('tenant_id')
        run_async = options.get('async', False)
        
        self.stdout.write(
            self.style.SUCCESS(f'Starting forecast task at {timezone.now()}')
        )
        
        if tenant_id:
            # Run for specific tenant
            try:
                tenant = Tenant.objects.get(id=tenant_id, is_active=True)
                self.stdout.write(f'Processing tenant: {tenant.name}')
                
                if run_async:
                    # Run asynchronously
                    task = run_tenant_forecast_task.delay(tenant_id)
                    self.stdout.write(
                        self.style.SUCCESS(f'Task queued with ID: {task.id}')
                    )
                else:
                    # Run synchronously
                    result = run_tenant_forecast_task(tenant_id)
                    self._display_result(result)
                    
            except Tenant.DoesNotExist:
                raise CommandError(f'Tenant {tenant_id} not found or inactive')
                
        else:
            # Run for all tenants
            self.stdout.write('Processing all active tenants...')
            
            if run_async:
                # Run asynchronously
                task = run_weekly_forecast_task.delay()
                self.stdout.write(
                    self.style.SUCCESS(f'Task queued with ID: {task.id}')
                )
            else:
                # Run synchronously
                result = run_weekly_forecast_task()
                self._display_result(result)
        
        self.stdout.write(
            self.style.SUCCESS('Forecast task completed')
        )

    def _display_result(self, result):
        """Display task result in a formatted way."""
        if result['status'] == 'success':
            self.stdout.write(
                self.style.SUCCESS(f"✓ {result['message']}")
            )
            if 'total_processed' in result:
                self.stdout.write(f"  Insights created: {result['total_processed']}")
            if 'tenant_count' in result:
                self.stdout.write(f"  Tenants processed: {result['tenant_count']}")
            if 'results' in result:
                for tenant_result in result['results']:
                    status_icon = "✓" if tenant_result['status'] == 'success' else "✗"
                    self.stdout.write(
                        f"  {status_icon} Tenant {tenant_result['tenant_id']}: "
                        f"{tenant_result['message']}"
                    )
        else:
            self.stdout.write(
                self.style.ERROR(f"✗ {result['message']}")
            )
