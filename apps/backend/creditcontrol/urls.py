"""
Credit Control URL patterns for the acurio_backend project.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import OverdueInvoiceViewSet, CreditActionViewSet

router = DefaultRouter()
router.register(r'overdue-invoices', OverdueInvoiceViewSet)
router.register(r'credit-actions', CreditActionViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
