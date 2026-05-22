"""
Rate limiting utilities for Acurio API endpoints.

Provides rate limiting for AI endpoints and other high-cost operations.
"""

from django.core.cache import cache
from django.http import JsonResponse
from django.utils import timezone
from django.conf import settings
import logging
from typing import Dict, Any, Optional
from functools import wraps
import json

logger = logging.getLogger(__name__)


class RateLimiter:
    """
    Rate limiter for API endpoints with tenant-aware limits.
    """
    
    def __init__(self, 
                 requests_per_minute: int = 60,
                 requests_per_hour: int = 1000,
                 requests_per_day: int = 10000,
                 burst_limit: int = 10):
        """
        Initialize rate limiter with limits.
        
        Args:
            requests_per_minute: Max requests per minute
            requests_per_hour: Max requests per hour  
            requests_per_day: Max requests per day
            burst_limit: Max burst requests in short time
        """
        self.requests_per_minute = requests_per_minute
        self.requests_per_hour = requests_per_hour
        self.requests_per_day = requests_per_day
        self.burst_limit = burst_limit
    
    def _get_cache_key(self, identifier: str, window: str) -> str:
        """Generate cache key for rate limiting."""
        return f"rate_limit:{identifier}:{window}"
    
    def _get_current_window(self, window: str) -> str:
        """Get current time window for rate limiting."""
        now = timezone.now()
        
        if window == 'minute':
            return now.strftime('%Y-%m-%d-%H-%M')
        elif window == 'hour':
            return now.strftime('%Y-%m-%d-%H')
        elif window == 'day':
            return now.strftime('%Y-%m-%d')
        else:
            return now.strftime('%Y-%m-%d-%H-%M-%S')
    
    def _get_window_ttl(self, window: str) -> int:
        """Get TTL for the window."""
        if window == 'minute':
            return 60
        elif window == 'hour':
            return 3600
        elif window == 'day':
            return 86400
        else:
            return 60
    
    def is_allowed(self, identifier: str, window: str = 'minute') -> Dict[str, Any]:
        """
        Check if request is allowed for the given identifier and window.
        
        Args:
            identifier: Unique identifier (user_id, tenant_id, ip_address)
            window: Time window ('minute', 'hour', 'day')
            
        Returns:
            Dictionary with allowed status and remaining requests
        """
        cache_key = self._get_cache_key(identifier, window)
        current_window = self._get_current_window(window)
        full_key = f"{cache_key}:{current_window}"
        
        # Get current count
        current_count = cache.get(full_key, 0)
        
        # Determine limit based on window
        if window == 'minute':
            limit = self.requests_per_minute
        elif window == 'hour':
            limit = self.requests_per_hour
        elif window == 'day':
            limit = self.requests_per_day
        else:
            limit = self.burst_limit
        
        # Check if limit exceeded
        if current_count >= limit:
            return {
                'allowed': False,
                'limit': limit,
                'remaining': 0,
                'reset_time': self._get_window_ttl(window),
                'current_count': current_count
            }
        
        # Increment counter
        cache.set(full_key, current_count + 1, self._get_window_ttl(window))
        
        return {
            'allowed': True,
            'limit': limit,
            'remaining': limit - current_count - 1,
            'reset_time': self._get_window_ttl(window),
            'current_count': current_count + 1
        }
    
    def get_limits(self, identifier: str) -> Dict[str, Any]:
        """
        Get current rate limit status for all windows.
        
        Args:
            identifier: Unique identifier
            
        Returns:
            Dictionary with limits for all windows
        """
        limits = {}
        
        for window in ['minute', 'hour', 'day']:
            cache_key = self._get_cache_key(identifier, window)
            current_window = self._get_current_window(window)
            full_key = f"{cache_key}:{current_window}"
            
            current_count = cache.get(full_key, 0)
            
            if window == 'minute':
                limit = self.requests_per_minute
            elif window == 'hour':
                limit = self.requests_per_hour
            elif window == 'day':
                limit = self.requests_per_day
            
            limits[window] = {
                'current': current_count,
                'limit': limit,
                'remaining': max(0, limit - current_count),
                'reset_time': self._get_window_ttl(window)
            }
        
        return limits


# Global rate limiters for different endpoint types
AI_ENDPOINT_LIMITER = RateLimiter(
    requests_per_minute=10,  # AI endpoints are expensive
    requests_per_hour=100,
    requests_per_day=1000,
    burst_limit=5
)

API_LIMITER = RateLimiter(
    requests_per_minute=60,
    requests_per_hour=1000,
    requests_per_day=10000,
    burst_limit=20
)

HEALTH_CHECK_LIMITER = RateLimiter(
    requests_per_minute=120,  # Health checks can be frequent
    requests_per_hour=5000,
    requests_per_day=50000,
    burst_limit=50
)


def rate_limit(limiter: RateLimiter, 
               identifier_func=None, 
               window: str = 'minute',
               error_message: str = "Rate limit exceeded"):
    """
    Decorator for rate limiting API endpoints.
    
    Args:
        limiter: RateLimiter instance
        identifier_func: Function to get identifier from request
        window: Time window for rate limiting
        error_message: Error message when rate limited
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            # Get identifier
            if identifier_func:
                identifier = identifier_func(request)
            else:
                # Default to user ID or IP address
                if hasattr(request, 'user') and request.user.is_authenticated:
                    identifier = f"user:{request.user.id}"
                else:
                    identifier = f"ip:{request.META.get('REMOTE_ADDR', 'unknown')}"
            
            # Check rate limit
            result = limiter.is_allowed(identifier, window)
            
            if not result['allowed']:
                logger.warning(f"Rate limit exceeded for {identifier}: {result}")
                
                return JsonResponse({
                    'error': error_message,
                    'rate_limit': {
                        'limit': result['limit'],
                        'remaining': result['remaining'],
                        'reset_time': result['reset_time']
                    }
                }, status=429)
            
            # Add rate limit headers
            response = view_func(request, *args, **kwargs)
            if hasattr(response, 'data'):
                response['X-RateLimit-Limit'] = str(result['limit'])
                response['X-RateLimit-Remaining'] = str(result['remaining'])
                response['X-RateLimit-Reset'] = str(result['reset_time'])
            
            return response
        
        return wrapper
    return decorator


def get_tenant_identifier(request):
    """Get tenant-based identifier for rate limiting."""
    if hasattr(request, 'tenant_id') and request.tenant_id:
        return f"tenant:{request.tenant_id}"
    elif hasattr(request, 'user') and request.user.is_authenticated:
        return f"user:{request.user.id}"
    else:
        return f"ip:{request.META.get('REMOTE_ADDR', 'unknown')}"


def get_user_identifier(request):
    """Get user-based identifier for rate limiting."""
    if hasattr(request, 'user') and request.user.is_authenticated:
        return f"user:{request.user.id}"
    else:
        return f"ip:{request.META.get('REMOTE_ADDR', 'unknown')}"


def get_ip_identifier(request):
    """Get IP-based identifier for rate limiting."""
    return f"ip:{request.META.get('REMOTE_ADDR', 'unknown')}"


# Pre-configured rate limit decorators
ai_endpoint_rate_limit = rate_limit(
    AI_ENDPOINT_LIMITER,
    get_tenant_identifier,
    'minute',
    "AI endpoint rate limit exceeded. Please try again later."
)

api_rate_limit = rate_limit(
    API_LIMITER,
    get_user_identifier,
    'minute',
    "API rate limit exceeded. Please try again later."
)

health_check_rate_limit = rate_limit(
    HEALTH_CHECK_LIMITER,
    get_ip_identifier,
    'minute',
    "Health check rate limit exceeded."
)
