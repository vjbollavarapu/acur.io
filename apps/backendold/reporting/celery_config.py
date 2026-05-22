from celery import Celery
from celery.schedules import crontab
from django.conf import settings

# Create Celery app
app = Celery('reporting')

# Configure Celery
app.config_from_object('django.conf:settings', namespace='CELERY')

# Auto-discover tasks
app.autodiscover_tasks(['reporting'])

# Configure scheduled tasks
app.conf.beat_schedule = {
    # Process scheduled reports every hour
    'process-scheduled-reports': {
        'task': 'reporting.tasks.process_scheduled_reports',
        'schedule': crontab(minute=0),  # Every hour at minute 0
    },
    
    # Cleanup old reports daily at 2 AM
    'cleanup-old-reports': {
        'task': 'reporting.tasks.cleanup_old_reports',
        'schedule': crontab(hour=2, minute=0),  # Daily at 2:00 AM
    },
    
    # Generate daily reports at 9 AM
    'generate-daily-reports': {
        'task': 'reporting.tasks.generate_daily_reports',
        'schedule': crontab(hour=9, minute=0),  # Daily at 9:00 AM
    },
    
    # Generate weekly reports on Mondays at 9 AM
    'generate-weekly-reports': {
        'task': 'reporting.tasks.generate_weekly_reports',
        'schedule': crontab(hour=9, minute=0, day_of_week=1),  # Monday at 9:00 AM
    },
    
    # Generate monthly reports on the 1st at 9 AM
    'generate-monthly-reports': {
        'task': 'reporting.tasks.generate_monthly_reports',
        'schedule': crontab(hour=9, minute=0, day_of_month=1),  # 1st of month at 9:00 AM
    },
}

# Configure Celery settings
app.conf.update(
    # Task routing
    task_routes={
        'reporting.tasks.generate_scheduled_report': {'queue': 'reporting'},
        'reporting.tasks.generate_on_demand_report': {'queue': 'reporting'},
        'reporting.tasks.send_report_to_recipients': {'queue': 'notifications'},
        'reporting.tasks.process_scheduled_reports': {'queue': 'scheduler'},
        'reporting.tasks.cleanup_old_reports': {'queue': 'maintenance'},
    },
    
    # Task time limits
    task_time_limit=1800,  # 30 minutes
    task_soft_time_limit=1500,  # 25 minutes
    
    # Retry configuration
    task_default_retry_delay=60,  # 1 minute
    task_max_retries=3,
    
    # Result backend
    result_expires=3600,  # 1 hour
    
    # Worker configuration
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    
    # Monitoring
    worker_send_task_events=True,
    task_send_sent_event=True,
)

# Additional periodic tasks can be added here
def setup_reporting_periodic_tasks():
    """Setup additional periodic tasks based on configuration"""
    
    # Add custom periodic tasks based on tenant configurations
    # This could be called from Django management commands or admin interface
    
    custom_tasks = {
        # Example: Custom quarterly reports
        'generate-quarterly-reports': {
            'task': 'reporting.tasks.generate_quarterly_reports',
            'schedule': crontab(hour=9, minute=0, day_of_month=1, month_of_year='1,4,7,10'),  # Quarterly
        },
        
        # Example: Custom yearly reports
        'generate-yearly-reports': {
            'task': 'reporting.tasks.generate_yearly_reports',
            'schedule': crontab(hour=9, minute=0, day_of_month=1, month_of_year=1),  # January 1st
        },
    }
    
    # Add custom tasks to beat schedule
    app.conf.beat_schedule.update(custom_tasks)

# Task decorators for specific queues
def reporting_task(*args, **kwargs):
    """Decorator for reporting tasks with default queue"""
    kwargs.setdefault('queue', 'reporting')
    return app.task(*args, **kwargs)

def notification_task(*args, **kwargs):
    """Decorator for notification tasks with default queue"""
    kwargs.setdefault('queue', 'notifications')
    return app.task(*args, **kwargs)

def scheduler_task(*args, **kwargs):
    """Decorator for scheduler tasks with default queue"""
    kwargs.setdefault('queue', 'scheduler')
    return app.task(*args, **kwargs)

def maintenance_task(*args, **kwargs):
    """Decorator for maintenance tasks with default queue"""
    kwargs.setdefault('queue', 'maintenance')
    return app.task(*args, **kwargs)

# Health check task
@app.task
def health_check():
    """Simple health check task"""
    return {'status': 'healthy', 'timestamp': '2024-01-01T00:00:00Z'}

# Task monitoring
@app.task
def get_queue_status():
    """Get status of all queues"""
    inspect = app.control.inspect()
    
    active_tasks = inspect.active()
    scheduled_tasks = inspect.scheduled()
    reserved_tasks = inspect.reserved()
    
    return {
        'active': active_tasks,
        'scheduled': scheduled_tasks,
        'reserved': reserved_tasks,
    }

# Error handling
@app.task(bind=True)
def error_handler(self, exc, task_id, args, kwargs, einfo):
    """Global error handler for all tasks"""
    print(f'Task {task_id} raised exception: {exc}')
    print(f'Exception info: {einfo}')

# Task success callback
@app.task(bind=True)
def success_handler(self, retval, task_id, args, kwargs):
    """Global success handler for all tasks"""
    print(f'Task {task_id} completed successfully with result: {retval}')

# Configure error and success handlers
app.conf.update(
    task_annotations={
        '*': {
            'on_failure': error_handler,
            'on_success': success_handler,
        }
    }
)
