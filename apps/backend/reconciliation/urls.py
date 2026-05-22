"""
Reconciliation URL patterns for the prjdjango project.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    TransactionViewSet, MatchResultViewSet, ReconciliationBatchViewSet, 
    ReviewQueueViewSet, BankTransactionViewSet, BillViewSet, InvoiceViewSet,
    FileUploadView, ReconciliationRunViewSet
)

router = DefaultRouter()
router.register(r'transactions', TransactionViewSet)
router.register(r'match-results', MatchResultViewSet)
router.register(r'batches', ReconciliationBatchViewSet)
router.register(r'review-queue', ReviewQueueViewSet)
router.register(r'bank-transactions', BankTransactionViewSet)
router.register(r'bills', BillViewSet)
router.register(r'invoices', InvoiceViewSet)
router.register(r'runs', ReconciliationRunViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('upload/<str:source>/', FileUploadView.as_view(), name='file-upload'),
]