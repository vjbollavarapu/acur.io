from django.apps import AppConfig


class AuditTrailConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'audit_trail'
    verbose_name = 'Audit Trail'
    
    def ready(self):
        """
        Import signals when the app is ready.
        """
        import audit_trail.signals