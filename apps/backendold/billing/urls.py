from django.urls import path
from . import views

urlpatterns = [
    # Subscription plans
    path('plans/', views.SubscriptionPlanListView.as_view(), name='subscription-plan-list'),
    
    # Tenant subscription
    path('subscription/', views.TenantSubscriptionView.as_view(), name='tenant-subscription'),
    
    # Billing transactions
    path('transactions/', views.BillingTransactionListView.as_view(), name='billing-transaction-list'),
    
    # Commissions
    path('commissions/', views.CommissionListView.as_view(), name='commission-list'),
    
    # Usage metrics
    path('usage/', views.UsageMetricsListView.as_view(), name='usage-metrics-list'),
    
    # Analytics endpoints
    path('analytics/billing-stats/', views.billing_stats, name='billing-stats'),
    path('analytics/commission-stats/', views.commission_stats, name='commission-stats'),
    path('analytics/usage-stats/', views.usage_stats, name='usage-stats'),
    path('analytics/revenue-trends/', views.revenue_trends, name='revenue-trends'),
    path('analytics/tenant-usage/', views.tenant_usage_analytics, name='tenant-usage-analytics'),
    path('analytics/partner-performance/', views.partner_performance, name='partner-performance'),
]
