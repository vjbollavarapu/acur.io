"""
Core URL patterns for the prjdjango project.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SystemConfigurationViewSet
from .ai_views import (
    start_reconciliation, start_tax_classification, start_forecast,
    start_anomaly_detection, check_health, get_task_result, cancel_task_request
)
from .health_views import health_check, detailed_health, system_metrics, tenant_health

router = DefaultRouter()
router.register(r'configurations', SystemConfigurationViewSet)

urlpatterns = [
    path('', include(router.urls)),
    
    # AI Engine endpoints
    path('ai/reconcile/', start_reconciliation, name='ai-reconcile'),
    path('ai/classify/', start_tax_classification, name='ai-classify'),
    path('ai/forecast/', start_forecast, name='ai-forecast'),
    path('ai/anomaly/', start_anomaly_detection, name='ai-anomaly'),
    path('ai/health/', check_health, name='ai-health'),
    path('ai/tasks/<str:task_id>/', get_task_result, name='ai-task-result'),
    path('ai/tasks/<str:task_id>/cancel/', cancel_task_request, name='ai-cancel-task'),
    
    # Health monitoring endpoints
    path('health/', health_check, name='health-check'),
    path('health/detailed/', detailed_health, name='detailed-health'),
    path('health/metrics/', system_metrics, name='system-metrics'),
    path('health/tenant/', tenant_health, name='tenant-health'),
]
