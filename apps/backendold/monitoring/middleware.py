import time
import logging
from django.utils.deprecation import MiddlewareMixin
from django.db import models
from .models import PerformanceMetric

logger = logging.getLogger(__name__)


class PerformanceMonitoringMiddleware(MiddlewareMixin):
    """
    Middleware to track API performance metrics
    """
    
    def process_request(self, request):
        request._start_time = time.time()
        return None
    
    def process_response(self, request, response):
        if hasattr(request, '_start_time'):
            response_time = (time.time() - request._start_time) * 1000  # Convert to milliseconds
            
            # Only track API requests
            if request.path.startswith('/api/'):
                try:
                    # Get tenant from request if available
                    tenant = getattr(request, 'tenant', None)
                    user = getattr(request, 'user', None) if hasattr(request, 'user') else None
                    
                    # Only create metrics if we have a tenant context or if it's a public endpoint
                    if tenant or request.path.startswith('/api/public/'):
                        PerformanceMetric.objects.create(
                            metric_type='api_response_time',
                            endpoint=request.path,
                            method=request.method,
                            response_time=response_time,
                            status_code=response.status_code,
                            tenant=tenant,
                            user=user if user and not user.is_anonymous else None,
                            metadata={
                                'user_agent': request.META.get('HTTP_USER_AGENT', ''),
                                'ip_address': self.get_client_ip(request),
                            }
                        )
                except Exception as e:
                    logger.warning(f"Failed to record performance metric: {e}")
        
        return response
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class SystemMetricsMiddleware(MiddlewareMixin):
    """
    Middleware to collect system metrics
    """
    
    def process_request(self, request):
        # This could be used to collect additional system metrics
        # For now, we'll rely on the metrics endpoint
        return None
