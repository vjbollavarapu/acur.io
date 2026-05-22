import time
import psutil
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views import View
from django.db import connection
from django.core.cache import cache
from django.conf import settings
import json
import logging

from .models import SystemMetric, Alert, HealthCheck, PerformanceMetric, BusinessMetric
from tenants.models import Tenant
from users.models import User

logger = logging.getLogger(__name__)


class MetricsView(View):
    """
    Prometheus metrics endpoint
    """
    
    def get(self, request):
        """Generate Prometheus format metrics"""
        metrics = []
        
        # System metrics
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        metrics.extend([
            f'# HELP acurio_cpu_usage_percent CPU usage percentage',
            f'# TYPE acurio_cpu_usage_percent gauge',
            f'acurio_cpu_usage_percent {cpu_percent}',
            '',
            f'# HELP acurio_memory_usage_percent Memory usage percentage',
            f'# TYPE acurio_memory_usage_percent gauge',
            f'acurio_memory_usage_percent {memory.percent}',
            '',
            f'# HELP acurio_disk_usage_percent Disk usage percentage',
            f'# TYPE acurio_disk_usage_percent gauge',
            f'acurio_disk_usage_percent {disk.percent}',
            '',
        ])
        
        # Database metrics
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM django_migrations")
            migration_count = cursor.fetchone()[0]
            
            cursor.execute("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public'")
            table_count = cursor.fetchone()[0]
        
        metrics.extend([
            f'# HELP acurio_database_migrations_total Total number of database migrations',
            f'# TYPE acurio_database_migrations_total counter',
            f'acurio_database_migrations_total {migration_count}',
            '',
            f'# HELP acurio_database_tables_total Total number of database tables',
            f'# TYPE acurio_database_tables_total gauge',
            f'acurio_database_tables_total {table_count}',
            '',
        ])
        
        # Redis metrics
        try:
            redis_info = cache._cache.get_client().info()
            metrics.extend([
                f'# HELP acurio_redis_connected_clients Redis connected clients',
                f'# TYPE acurio_redis_connected_clients gauge',
                f'acurio_redis_connected_clients {redis_info.get("connected_clients", 0)}',
                '',
                f'# HELP acurio_redis_used_memory_bytes Redis used memory in bytes',
                f'# TYPE acurio_redis_used_memory_bytes gauge',
                f'acurio_redis_used_memory_bytes {redis_info.get("used_memory", 0)}',
                '',
            ])
        except Exception as e:
            logger.warning(f"Failed to get Redis metrics: {e}")
        
        # Business metrics
        tenant_count = Tenant.objects.count()
        user_count = User.objects.count()
        
        metrics.extend([
            f'# HELP acurio_tenants_total Total number of tenants',
            f'# TYPE acurio_tenants_total gauge',
            f'acurio_tenants_total {tenant_count}',
            '',
            f'# HELP acurio_users_total Total number of users',
            f'# TYPE acurio_users_total gauge',
            f'acurio_users_total {user_count}',
            '',
        ])
        
        # Performance metrics from database
        recent_metrics = PerformanceMetric.objects.filter(
            timestamp__gte=time.time() - 3600  # Last hour
        ).values('metric_type').annotate(
            avg_response_time=models.Avg('response_time'),
            count=models.Count('id')
        )
        
        for metric in recent_metrics:
            metric_name = metric['metric_type'].replace('_', '_')
            metrics.extend([
                f'# HELP acurio_{metric_name}_avg_response_time_seconds Average response time for {metric["metric_type"]}',
                f'# TYPE acurio_{metric_name}_avg_response_time_seconds gauge',
                f'acurio_{metric_name}_avg_response_time_seconds {metric["avg_response_time"] / 1000:.3f}',
                '',
                f'# HELP acurio_{metric_name}_total Total requests for {metric["metric_type"]}',
                f'# TYPE acurio_{metric_name}_total counter',
                f'acurio_{metric_name}_total {metric["count"]}',
                '',
            ])
        
        return JsonResponse({
            'metrics': '\n'.join(metrics)
        }, content_type='text/plain')


@require_http_methods(["GET"])
def health_check(request):
    """System health check endpoint"""
    health_status = {
        'status': 'healthy',
        'timestamp': time.time(),
        'services': {}
    }
    
    # Database health
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            health_status['services']['database'] = 'healthy'
    except Exception as e:
        health_status['services']['database'] = 'unhealthy'
        health_status['status'] = 'unhealthy'
        health_status['database_error'] = str(e)
    
    # Redis health
    try:
        cache.set('health_check', 'ok', 10)
        cache.get('health_check')
        health_status['services']['redis'] = 'healthy'
    except Exception as e:
        health_status['services']['redis'] = 'unhealthy'
        health_status['status'] = 'unhealthy'
        health_status['redis_error'] = str(e)
    
    # System resources
    cpu_percent = psutil.cpu_percent(interval=1)
    memory_percent = psutil.virtual_memory().percent
    disk_percent = psutil.disk_usage('/').percent
    
    health_status['system'] = {
        'cpu_percent': cpu_percent,
        'memory_percent': memory_percent,
        'disk_percent': disk_percent
    }
    
    # Check thresholds
    if cpu_percent > 90 or memory_percent > 90 or disk_percent > 90:
        health_status['status'] = 'degraded'
    
    return JsonResponse(health_status)


@require_http_methods(["POST"])
@csrf_exempt
def webhook_alert(request):
    """Webhook endpoint for Prometheus alerts"""
    try:
        data = json.loads(request.body)
        
        for alert in data.get('alerts', []):
            Alert.objects.create(
                name=alert.get('labels', {}).get('alertname', 'Unknown Alert'),
                description=alert.get('annotations', {}).get('description', ''),
                severity=alert.get('labels', {}).get('severity', 'info'),
                status='active',
                source='prometheus',
                metadata=alert
            )
        
        return JsonResponse({'status': 'success'})
    
    except Exception as e:
        logger.error(f"Failed to process alert webhook: {e}")
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)


@require_http_methods(["GET"])
def system_stats(request):
    """System statistics endpoint"""
    stats = {
        'system': {
            'cpu_percent': psutil.cpu_percent(interval=1),
            'memory_percent': psutil.virtual_memory().percent,
            'disk_percent': psutil.disk_usage('/').percent,
        },
        'database': {
            'tenants': Tenant.objects.count(),
            'users': User.objects.count(),
        },
        'alerts': {
            'active': Alert.objects.filter(status='active').count(),
            'critical': Alert.objects.filter(severity='critical', status='active').count(),
        },
        'performance': {
            'avg_response_time': PerformanceMetric.objects.aggregate(
                avg_response_time=models.Avg('response_time')
            )['avg_response_time'] or 0,
        }
    }
    
    return JsonResponse(stats)
