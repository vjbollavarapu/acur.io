"""
Health monitoring system for Acurio backend.

Provides comprehensive health checks for all system components.
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List
from django.db import connection
from django.core.cache import cache
from django.conf import settings
from django.utils import timezone

from core.services.ai_client import check_ai_engine_health_sync
from accounts.models import Tenant, User
from reconciliation.models import Transaction, MatchResult, ReviewQueue
from advisory.models import AdvisoryInsight
from audit_trail.models import AuditLog

logger = logging.getLogger(__name__)


class HealthChecker:
    """
    Comprehensive health checker for all system components.
    """
    
    def __init__(self):
        self.checks = {
            'database': self._check_database,
            'cache': self._check_cache,
            'ai_engine': self._check_ai_engine,
            'celery': self._check_celery,
            'data_integrity': self._check_data_integrity,
            'performance': self._check_performance,
        }
    
    def run_all_checks(self) -> Dict[str, Any]:
        """
        Run all health checks and return comprehensive status.
        
        Returns:
            Dictionary with overall status and individual check results
        """
        results = {}
        overall_status = 'healthy'
        critical_issues = []
        warnings = []
        
        for check_name, check_func in self.checks.items():
            try:
                result = check_func()
                results[check_name] = result
                
                if result['status'] == 'unhealthy':
                    overall_status = 'unhealthy'
                    critical_issues.append(f"{check_name}: {result.get('message', 'Unknown error')}")
                elif result['status'] == 'degraded':
                    if overall_status == 'healthy':
                        overall_status = 'degraded'
                    warnings.append(f"{check_name}: {result.get('message', 'Performance issue')}")
                    
            except Exception as e:
                logger.error(f"Health check {check_name} failed: {str(e)}")
                results[check_name] = {
                    'status': 'unhealthy',
                    'message': f"Check failed: {str(e)}",
                    'timestamp': timezone.now().isoformat()
                }
                overall_status = 'unhealthy'
                critical_issues.append(f"{check_name}: Check failed - {str(e)}")
        
        return {
            'overall_status': overall_status,
            'timestamp': timezone.now().isoformat(),
            'critical_issues': critical_issues,
            'warnings': warnings,
            'checks': results
        }
    
    def _check_database(self) -> Dict[str, Any]:
        """Check database connectivity and performance."""
        try:
            with connection.cursor() as cursor:
                # Test basic connectivity
                cursor.execute("SELECT 1")
                
                # Check for slow queries (simplified)
                cursor.execute("""
                    SELECT COUNT(*) FROM information_schema.processlist 
                    WHERE command != 'Sleep' AND time > 30
                """)
                slow_queries = cursor.fetchone()[0]
                
                # Check database size
                cursor.execute("""
                    SELECT ROUND(SUM(data_length + index_length) / 1024 / 1024, 2) AS 'DB Size in MB'
                    FROM information_schema.tables 
                    WHERE table_schema = DATABASE()
                """)
                db_size = cursor.fetchone()[0] or 0
                
                status = 'healthy'
                message = f"Database healthy. Size: {db_size}MB"
                
                if slow_queries > 5:
                    status = 'degraded'
                    message += f". Warning: {slow_queries} slow queries detected"
                
                return {
                    'status': status,
                    'message': message,
                    'metrics': {
                        'slow_queries': slow_queries,
                        'database_size_mb': db_size
                    },
                    'timestamp': timezone.now().isoformat()
                }
                
        except Exception as e:
            return {
                'status': 'unhealthy',
                'message': f"Database connection failed: {str(e)}",
                'timestamp': timezone.now().isoformat()
            }
    
    def _check_cache(self) -> Dict[str, Any]:
        """Check Redis cache connectivity and performance."""
        try:
            # Test cache operations
            test_key = 'health_check_test'
            test_value = 'test_value'
            
            # Set and get test
            cache.set(test_key, test_value, timeout=60)
            retrieved_value = cache.get(test_key)
            
            if retrieved_value != test_value:
                return {
                    'status': 'unhealthy',
                    'message': 'Cache read/write test failed',
                    'timestamp': timezone.now().isoformat()
                }
            
            # Clean up test key
            cache.delete(test_key)
            
            # Check cache info
            cache_info = cache._cache.get_client().info()
            memory_usage = cache_info.get('used_memory_human', 'Unknown')
            connected_clients = cache_info.get('connected_clients', 0)
            
            return {
                'status': 'healthy',
                'message': f'Cache healthy. Memory: {memory_usage}, Clients: {connected_clients}',
                'metrics': {
                    'memory_usage': memory_usage,
                    'connected_clients': connected_clients
                },
                'timestamp': timezone.now().isoformat()
            }
            
        except Exception as e:
            return {
                'status': 'unhealthy',
                'message': f"Cache connection failed: {str(e)}",
                'timestamp': timezone.now().isoformat()
            }
    
    def _check_ai_engine(self) -> Dict[str, Any]:
        """Check AI Engine service health."""
        try:
            health_result = check_ai_engine_health_sync()
            
            if health_result.get('status') == 'healthy':
                return {
                    'status': 'healthy',
                    'message': 'AI Engine is operational',
                    'metrics': health_result.get('services', {}),
                    'timestamp': timezone.now().isoformat()
                }
            elif health_result.get('status') == 'degraded':
                return {
                    'status': 'degraded',
                    'message': health_result.get('message', 'AI Engine has issues'),
                    'metrics': health_result.get('services', {}),
                    'timestamp': timezone.now().isoformat()
                }
            else:
                return {
                    'status': 'unhealthy',
                    'message': health_result.get('message', 'AI Engine is down'),
                    'timestamp': timezone.now().isoformat()
                }
                
        except Exception as e:
            return {
                'status': 'unhealthy',
                'message': f"AI Engine health check failed: {str(e)}",
                'timestamp': timezone.now().isoformat()
            }
    
    def _check_celery(self) -> Dict[str, Any]:
        """Check Celery worker and task queue health."""
        try:
            from celery import current_app
            
            # Check active workers
            inspect = current_app.control.inspect()
            active_workers = inspect.active()
            
            if not active_workers:
                return {
                    'status': 'unhealthy',
                    'message': 'No active Celery workers found',
                    'timestamp': timezone.now().isoformat()
                }
            
            worker_count = len(active_workers)
            
            # Check scheduled tasks
            scheduled = inspect.scheduled()
            total_scheduled = sum(len(tasks) for tasks in (scheduled or {}).values())
            
            # Check registered tasks
            registered = inspect.registered()
            total_registered = sum(len(tasks) for tasks in (registered or {}).values())
            
            status = 'healthy'
            message = f'Celery healthy. Workers: {worker_count}, Scheduled: {total_scheduled}'
            
            if worker_count < 2:
                status = 'degraded'
                message += '. Warning: Low worker count'
            
            return {
                'status': status,
                'message': message,
                'metrics': {
                    'active_workers': worker_count,
                    'scheduled_tasks': total_scheduled,
                    'registered_tasks': total_registered
                },
                'timestamp': timezone.now().isoformat()
            }
            
        except Exception as e:
            return {
                'status': 'unhealthy',
                'message': f"Celery health check failed: {str(e)}",
                'timestamp': timezone.now().isoformat()
            }
    
    def _check_data_integrity(self) -> Dict[str, Any]:
        """Check data integrity across the system."""
        try:
            issues = []
            
            # Check for orphaned records
            orphaned_transactions = Transaction.objects.filter(
                tenant_id__isnull=True
            ).count()
            
            if orphaned_transactions > 0:
                issues.append(f"{orphaned_transactions} transactions without tenant_id")
            
            # Check for inconsistent match results
            inconsistent_matches = MatchResult.objects.filter(
                transaction__isnull=True
            ).count()
            
            if inconsistent_matches > 0:
                issues.append(f"{inconsistent_matches} match results without transactions")
            
            # Check for old pending review items
            old_review_items = ReviewQueue.objects.filter(
                decision='PENDING',
                created_at__lt=timezone.now() - timedelta(days=7)
            ).count()
            
            if old_review_items > 0:
                issues.append(f"{old_review_items} review items pending for >7 days")
            
            if issues:
                return {
                    'status': 'degraded',
                    'message': f"Data integrity issues found: {'; '.join(issues)}",
                    'metrics': {
                        'orphaned_transactions': orphaned_transactions,
                        'inconsistent_matches': inconsistent_matches,
                        'old_review_items': old_review_items
                    },
                    'timestamp': timezone.now().isoformat()
                }
            else:
                return {
                    'status': 'healthy',
                    'message': 'Data integrity checks passed',
                    'timestamp': timezone.now().isoformat()
                }
                
        except Exception as e:
            return {
                'status': 'unhealthy',
                'message': f"Data integrity check failed: {str(e)}",
                'timestamp': timezone.now().isoformat()
            }
    
    def _check_performance(self) -> Dict[str, Any]:
        """Check system performance metrics."""
        try:
            # Get recent activity metrics
            now = timezone.now()
            last_hour = now - timedelta(hours=1)
            last_day = now - timedelta(days=1)
            
            # Transaction processing rate
            recent_transactions = Transaction.objects.filter(
                created_at__gte=last_hour
            ).count()
            
            # Match processing rate
            recent_matches = MatchResult.objects.filter(
                created_at__gte=last_hour
            ).count()
            
            # Review queue backlog
            pending_reviews = ReviewQueue.objects.filter(
                decision='PENDING'
            ).count()
            
            # Advisory insights generated
            recent_insights = AdvisoryInsight.objects.filter(
                created_at__gte=last_day
            ).count()
            
            # Calculate performance score
            performance_score = 100
            
            if recent_transactions == 0:
                performance_score -= 20  # No recent activity
            
            if pending_reviews > 100:
                performance_score -= 30  # High review backlog
            
            if recent_matches == 0 and recent_transactions > 0:
                performance_score -= 25  # No matches for new transactions
            
            if performance_score >= 80:
                status = 'healthy'
                message = f'Performance good (Score: {performance_score})'
            elif performance_score >= 60:
                status = 'degraded'
                message = f'Performance degraded (Score: {performance_score})'
            else:
                status = 'unhealthy'
                message = f'Performance poor (Score: {performance_score})'
            
            return {
                'status': status,
                'message': message,
                'metrics': {
                    'performance_score': performance_score,
                    'recent_transactions': recent_transactions,
                    'recent_matches': recent_matches,
                    'pending_reviews': pending_reviews,
                    'recent_insights': recent_insights
                },
                'timestamp': timezone.now().isoformat()
            }
            
        except Exception as e:
            return {
                'status': 'unhealthy',
                'message': f"Performance check failed: {str(e)}",
                'timestamp': timezone.now().isoformat()
            }


def get_system_health() -> Dict[str, Any]:
    """
    Get comprehensive system health status.
    
    Returns:
        Dictionary with overall health status and detailed metrics
    """
    checker = HealthChecker()
    return checker.run_all_checks()


def get_quick_health() -> Dict[str, Any]:
    """
    Get quick health status for basic monitoring.
    
    Returns:
        Simplified health status
    """
    try:
        # Quick database check
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        
        # Quick cache check
        cache.set('quick_health_test', 'ok', timeout=10)
        cache.get('quick_health_test')
        cache.delete('quick_health_test')
        
        return {
            'status': 'healthy',
            'timestamp': timezone.now().isoformat(),
            'message': 'System operational'
        }
        
    except Exception as e:
        return {
            'status': 'unhealthy',
            'timestamp': timezone.now().isoformat(),
            'message': f'System check failed: {str(e)}'
        }
