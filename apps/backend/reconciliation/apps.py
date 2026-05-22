"""
Reconciliation app configuration.
"""

from django.apps import AppConfig


class ReconciliationConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'reconciliation'
    verbose_name = 'Transaction Reconciliation'
    
    def ready(self):
        """Import signal handlers when app is ready."""
        try:
            import reconciliation.signals
        except ImportError:
            pass