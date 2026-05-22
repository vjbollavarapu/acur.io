from django.apps import AppConfig


class AdminConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'admin'
    verbose_name = 'Admin Management'
    
    def ready(self):
        """Initialize admin app when ready"""
        import admin.signals  # noqa
