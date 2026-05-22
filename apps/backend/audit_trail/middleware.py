"""
Audit Trail middleware for capturing request context.

Captures user, IP address, and user agent from HTTP requests
for audit logging.
"""

from django.utils.deprecation import MiddlewareMixin
from django.contrib.auth.models import AnonymousUser
from audit_trail.signals import set_audit_context, clear_audit_context


class AuditTrailMiddleware(MiddlewareMixin):
    """
    Middleware to capture request context for audit logging.
    
    Sets up thread-local storage with user, IP address, and user agent
    information for automatic audit logging.
    """
    
    def process_request(self, request):
        """
        Process incoming request and set audit context.
        """
        # Get user from request
        user = getattr(request, 'user', None)
        if isinstance(user, AnonymousUser):
            user = None
        
        # Get IP address
        ip_address = self.get_client_ip(request)
        
        # Get user agent
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        
        # Set audit context
        set_audit_context(
            user=user,
            ip_address=ip_address,
            user_agent=user_agent
        )
    
    def process_response(self, request, response):
        """
        Process response and clear audit context.
        """
        # Clear audit context
        clear_audit_context()
        return response
    
    def get_client_ip(self, request):
        """
        Get the client IP address from request.
        
        Args:
            request: Django request object
            
        Returns:
            str: Client IP address
        """
        # Check for forwarded IP (behind proxy/load balancer)
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            # Take the first IP in the list
            ip = x_forwarded_for.split(',')[0].strip()
            return ip
        
        # Check for real IP header
        x_real_ip = request.META.get('HTTP_X_REAL_IP')
        if x_real_ip:
            return x_real_ip
        
        # Fall back to remote address
        return request.META.get('REMOTE_ADDR', '')
