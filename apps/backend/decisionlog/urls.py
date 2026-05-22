"""
Decision Log URL configuration.

Defines URL patterns for decision log API endpoints.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DecisionLogViewSet, DecisionLogExportView

router = DefaultRouter()
router.register(r'decisionlog', DecisionLogViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('export.csv', DecisionLogExportView.as_view(), name='decisionlog-export-csv'),
    path('export.pdf', DecisionLogExportView.as_view(), name='decisionlog-export-pdf'),
]
