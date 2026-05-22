"""
Compliance URL patterns for the prjdjango project.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TaxRuleViewSet, TaxFilingViewSet, TaxCategoryViewSet, ComplianceFileUploadView, ComplianceResultViewSet, TaxAnalysisView, TrialBalanceViewSet, FinancialReportViewSet, TaxForecastView, ForecastResultViewSet

router = DefaultRouter()
router.register(r'tax/rules', TaxRuleViewSet)
router.register(r'tax/filings', TaxFilingViewSet)
router.register(r'tax/categories', TaxCategoryViewSet)
router.register(r'compliance/results', ComplianceResultViewSet)
router.register(r'trial-balance', TrialBalanceViewSet)
router.register(r'financial-reports', FinancialReportViewSet)
router.register(r'forecast-results', ForecastResultViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('upload/<str:report_type>/', ComplianceFileUploadView.as_view(), name='compliance-file-upload'),
    path('run_tax_analysis/', TaxAnalysisView.as_view(), name='run-tax-analysis'),
    path('run_tax_forecast/', TaxForecastView.as_view(), name='run-tax-forecast'),
]