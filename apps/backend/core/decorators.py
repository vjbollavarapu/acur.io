"""
Core decorators for Acurio application.

Provides decorators for feature flags and other common functionality.
"""

from functools import wraps
from django.conf import settings
from django.http import JsonResponse
from rest_framework.response import Response
from rest_framework import status


def feature_flag_required(feature_name):
    """
    Decorator to check if a feature is enabled before allowing access to a view.
    
    Args:
        feature_name (str): Name of the feature flag to check
        
    Returns:
        Decorated function that returns 404 if feature is disabled
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not getattr(settings, 'ACURIO_FEATURES', {}).get(feature_name, True):
                if hasattr(request, 'accepted_renderer') and request.accepted_renderer:
                    # DRF view
                    return Response(
                        {"error": f"Feature '{feature_name}' is not available"},
                        status=status.HTTP_404_NOT_FOUND
                    )
                else:
                    # Django view
                    return JsonResponse(
                        {"error": f"Feature '{feature_name}' is not available"},
                        status=404
                    )
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def feature_flag_required_class(feature_name):
    """
    Class-based decorator for DRF ViewSets and APIViews.
    
    Args:
        feature_name (str): Name of the feature flag to check
    """
    def decorator(cls):
        original_dispatch = cls.dispatch
        
        def dispatch(self, request, *args, **kwargs):
            if not getattr(settings, 'ACURIO_FEATURES', {}).get(feature_name, True):
                return Response(
                    {"error": f"Feature '{feature_name}' is not available"},
                    status=status.HTTP_404_NOT_FOUND
                )
            return original_dispatch(self, request, *args, **kwargs)
        
        cls.dispatch = dispatch
        return cls
    return decorator
