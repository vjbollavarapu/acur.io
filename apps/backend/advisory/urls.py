"""
Advisory URL patterns for the prjdjango project.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    AdvisoryInsightViewSet, AdvisoryRefreshView, AdvisoryExportView,
    FeedbackView, RetrainView
)

router = DefaultRouter()
router.register(r'insights', AdvisoryInsightViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('refresh/', AdvisoryRefreshView.as_view(), name='advisory-refresh'),
    path('export.csv', AdvisoryExportView.as_view(), name='advisory-export-csv'),
    path('export.pdf', AdvisoryExportView.as_view(), name='advisory-export-pdf'),
    path('feedback/', FeedbackView.as_view(), name='advisory-feedback'),
    path('retrain/', RetrainView.as_view(), name='advisory-retrain'),
]