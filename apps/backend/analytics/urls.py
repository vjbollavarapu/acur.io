"""
Analytics URL patterns.
"""

from django.urls import path
from .views import AnomaliesDetectionView

urlpatterns = [
    path('anomalies/', AnomaliesDetectionView.as_view(), name='anomalies-detection'),
]
