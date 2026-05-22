"""
Compliance app configuration.
"""

from django.apps import AppConfig


class ComplianceConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'compliance'
    verbose_name = 'Tax Compliance'
    
    def ready(self):
        """Import signal handlers when app is ready."""
        try:
            import compliance.signals
        except ImportError:
            pass