from django.apps import AppConfig


class AdminManagementConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'admin_management'
    verbose_name = 'Admin Management'
    
    def ready(self):
        """Initialize admin app when ready"""
        import admin_management.signals  # noqa
