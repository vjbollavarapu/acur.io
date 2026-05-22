"""
Celery configuration for acurio_backend.

Handles async task processing and periodic scheduling.
"""

import os
from celery import Celery
from celery.schedules import crontab
from django.conf import settings

# Set the default Django settings module for the 'celery' program.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'acurio_backend.settings')

app = Celery('acurio_backend')

# Using a string here means the worker doesn't have to serialize
# the configuration object to child processes.
app.config_from_object('django.conf:settings', namespace='CELERY')

# Load task modules from all registered Django apps.
app.autodiscover_tasks()

# Celery Beat schedule configuration
app.conf.beat_schedule = {
    'weekly-forecast-task': {
        'task': 'advisory.tasks.run_weekly_forecast_task',
        'schedule': 60.0 * 60.0 * 24.0 * 7.0,  # Run every 7 days (weekly)
        'options': {
            'expires': 60.0 * 60.0 * 24.0,  # Expire after 24 hours
        }
    },
    'cleanup-old-insights': {
        'task': 'advisory.tasks.cleanup_old_insights',
        'schedule': 60.0 * 60.0 * 24.0 * 3.0,  # Run every 3 days
        'options': {
            'expires': 60.0 * 60.0 * 12.0,  # Expire after 12 hours
        }
    },
    'generate-weekly-reports': {
        'task': 'advisory.tasks.generate_insight_report',
        'schedule': 60.0 * 60.0 * 24.0 * 7.0,  # Run every 7 days
        'args': (None,),  # Will be called for each tenant
        'options': {
            'expires': 60.0 * 60.0 * 24.0,  # Expire after 24 hours
        }
    },
    'cleanup-expired-invitations': {
        'task': 'core.tasks.cleanup_expired_invitations',
        'schedule': 60.0 * 60.0 * 6.0,  # Run every 6 hours
        'options': {
            'expires': 60.0 * 60.0 * 2.0,  # Expire after 2 hours
        }
    },
    'scheduled-reconciliation': {
        'task': 'core.tasks.scheduled_reconciliation',
        'schedule': 60.0 * 60.0 * 24.0,  # Run daily at midnight
        'options': {
            'expires': 60.0 * 60.0 * 4.0,  # Expire after 4 hours
        }
    },
    'scheduled-tax-analysis': {
        'task': 'core.tasks.scheduled_tax_analysis',
        'schedule': 60.0 * 60.0 * 24.0 * 7.0,  # Run weekly
        'options': {
            'expires': 60.0 * 60.0 * 8.0,  # Expire after 8 hours
        }
    },
    'advisory-refresh-weekly': {
        'task': 'core.tasks.advisory_refresh_weekly',
        'schedule': crontab(hour=8, minute=0, day_of_week=1),  # Every Monday at 08:00 UTC
        'options': {
            'expires': 60.0 * 60.0 * 4.0,  # Expire after 4 hours
        }
    },
    'advisory-credit-check': {
        'task': 'core.tasks.advisory_credit_check',
        'schedule': crontab(hour=9, minute=0, day_of_week=1),  # Every Monday at 09:00 UTC (after advisory refresh)
        'options': {
            'expires': 60.0 * 60.0 * 2.0,  # Expire after 2 hours
        }
    },
    'monthly-model-retrain': {
        'task': 'core.tasks.monthly_model_retrain',
        'schedule': crontab(hour=2, minute=0, day_of_month=1),  # First day of every month at 02:00 UTC
        'options': {
            'expires': 60.0 * 60.0 * 6.0,  # Expire after 6 hours
        }
    },
}

# Celery Beat timezone
app.conf.timezone = 'UTC'

# Task routing
app.conf.task_routes = {
    'advisory.tasks.*': {'queue': 'advisory'},
    'compliance.tasks.*': {'queue': 'compliance'},
    'reconciliation.tasks.*': {'queue': 'reconciliation'},
}

# Task result settings
app.conf.result_expires = 60 * 60 * 24 * 7  # 7 days

# Worker settings
app.conf.worker_prefetch_multiplier = 1
app.conf.task_acks_late = True
app.conf.worker_disable_rate_limits = True

# Error handling
app.conf.task_annotations = {
    'advisory.tasks.run_weekly_forecast_task': {
        'rate_limit': '1/h',  # Max 1 per hour
        'time_limit': 60 * 30,  # 30 minutes
        'soft_time_limit': 60 * 25,  # 25 minutes
    },
    'advisory.tasks.run_tenant_forecast_task': {
        'rate_limit': '10/m',  # Max 10 per minute
        'time_limit': 60 * 10,  # 10 minutes
        'soft_time_limit': 60 * 8,  # 8 minutes
    },
    'compliance.tasks.run_classification_task': {
        'rate_limit': '20/m',  # Max 20 per minute
        'time_limit': 60 * 15,  # 15 minutes
        'soft_time_limit': 60 * 12,  # 12 minutes
    },
    'reconciliation.tasks.run_reconciliation_task': {
        'rate_limit': '30/m',  # Max 30 per minute
        'time_limit': 60 * 20,  # 20 minutes
        'soft_time_limit': 60 * 18,  # 18 minutes
    },
    'core.tasks.cleanup_expired_invitations': {
        'rate_limit': '1/h',  # Max 1 per hour
        'time_limit': 60 * 5,  # 5 minutes
        'soft_time_limit': 60 * 4,  # 4 minutes
    },
    'core.tasks.scheduled_reconciliation': {
        'rate_limit': '1/d',  # Max 1 per day
        'time_limit': 60 * 60,  # 1 hour
        'soft_time_limit': 60 * 50,  # 50 minutes
    },
    'core.tasks.scheduled_tax_analysis': {
        'rate_limit': '1/w',  # Max 1 per week
        'time_limit': 60 * 30,  # 30 minutes
        'soft_time_limit': 60 * 25,  # 25 minutes
    },
    'core.tasks.advisory_credit_check': {
        'rate_limit': '1/w',  # Max 1 per week
        'time_limit': 60 * 20,  # 20 minutes
        'soft_time_limit': 60 * 18,  # 18 minutes
    },
}

# Monitoring
app.conf.worker_send_task_events = True
app.conf.task_send_sent_event = True

# Retry settings
app.conf.task_default_retry_delay = 60  # 1 minute
app.conf.task_max_retries = 3

# Serialization
app.conf.task_serializer = 'json'
app.conf.accept_content = ['json']
app.conf.result_serializer = 'json'

# Security
app.conf.worker_hijack_root_logger = False
app.conf.worker_log_color = False

# Logging
app.conf.worker_log_format = '[%(asctime)s: %(levelname)s/%(processName)s] %(message)s'
app.conf.worker_task_log_format = '[%(asctime)s: %(levelname)s/%(processName)s][%(task_name)s(%(task_id)s)] %(message)s'


@app.task(bind=True)
def debug_task(self):
    """Debug task for testing Celery setup."""
    print(f'Request: {self.request!r}')
    return 'Celery is working!'


# Periodic task management
def add_tenant_forecast_task(tenant_id):
    """
    Add a periodic forecast task for a specific tenant.
    
    Args:
        tenant_id (str): UUID of the tenant
    """
    from django_celery_beat.models import PeriodicTask, IntervalSchedule
    
    # Create interval schedule (weekly)
    schedule, created = IntervalSchedule.objects.get_or_create(
        every=7,
        period=IntervalSchedule.DAYS,
    )
    
    # Create periodic task
    task_name = f'tenant-forecast-{tenant_id}'
    PeriodicTask.objects.get_or_create(
        name=task_name,
        defaults={
            'task': 'advisory.tasks.run_tenant_forecast_task',
            'interval': schedule,
            'args': f'["{tenant_id}"]',
            'enabled': True,
        }
    )


def remove_tenant_forecast_task(tenant_id):
    """
    Remove periodic forecast task for a specific tenant.
    
    Args:
        tenant_id (str): UUID of the tenant
    """
    from django_celery_beat.models import PeriodicTask
    
    task_name = f'tenant-forecast-{tenant_id}'
    PeriodicTask.objects.filter(name=task_name).delete()
