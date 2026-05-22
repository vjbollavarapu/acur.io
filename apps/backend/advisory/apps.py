"""
Advisory app configuration.
"""

from django.apps import AppConfig


class AdvisoryConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'advisory'
    verbose_name = 'AI-Driven Advisory'
    
    def ready(self):
        """Import signal handlers when app is ready."""
        try:
            import advisory.signals
        except ImportError:
            pass