from django.urls import path
from . import views

urlpatterns = [
    # Metrics endpoint for Prometheus
    path('metrics/', views.MetricsView.as_view(), name='metrics'),
    
    # Health check endpoint
    path('health/', views.health_check, name='health-check'),
    
    # System statistics
    path('stats/', views.system_stats, name='system-stats'),
    
    # Alert webhook
    path('alerts/webhook/', views.webhook_alert, name='alert-webhook'),
]
