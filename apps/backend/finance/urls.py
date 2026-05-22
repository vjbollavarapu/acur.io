from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    RevenueViewSet, InvoiceViewSet, ReceiptViewSet, 
    FinancialMetricViewSet, FinancialDashboardViewSet
)

router = DefaultRouter()
router.register(r'revenue', RevenueViewSet)
router.register(r'invoices', InvoiceViewSet)
router.register(r'receipts', ReceiptViewSet)
router.register(r'metrics', FinancialMetricViewSet)
router.register(r'dashboard', FinancialDashboardViewSet, basename='dashboard')

urlpatterns = [
    path('', include(router.urls)),
]
