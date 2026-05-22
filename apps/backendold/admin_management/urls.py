from django.urls import path, include
from rest_framework.routers import DefaultRouter
from admin_management import views

app_name = 'admin_management'

# Create router for viewsets
router = DefaultRouter()

urlpatterns = [
    # Subscription Plans
    path('plans/', views.SubscriptionPlanListView.as_view(), name='subscription-plan-list'),
    path('plans/<int:pk>/', views.SubscriptionPlanDetailView.as_view(), name='subscription-plan-detail'),
    
    # Tenant Subscriptions
    path('subscriptions/', views.TenantSubscriptionListView.as_view(), name='tenant-subscription-list'),
    path('subscriptions/<int:pk>/', views.TenantSubscriptionDetailView.as_view(), name='tenant-subscription-detail'),
    
    # Subscription Management
    path('subscriptions/create/', views.create_subscription, name='create-subscription'),
    path('subscriptions/<int:subscription_id>/update/', views.update_subscription, name='update-subscription'),
    path('subscriptions/<int:subscription_id>/cancel/', views.cancel_subscription, name='cancel-subscription'),
    
    # Payment Methods
    path('payment-methods/', views.payment_methods, name='payment-methods'),
    path('payment-intent/', views.create_payment_intent, name='create-payment-intent'),
    
    # Usage Analytics
    path('usage-analytics/', views.UsageAnalyticsListView.as_view(), name='usage-analytics-list'),
    path('usage/track/', views.track_usage, name='track-usage'),
    path('usage/summary/', views.usage_summary, name='usage-summary'),
    path('usage/limits/', views.check_usage_limits, name='check-usage-limits'),
    path('usage/trends/', views.usage_trends, name='usage-trends'),
    
    # System Analytics (Admin only)
    path('system/analytics/', views.system_analytics, name='system-analytics'),
    path('tenants/<int:tenant_id>/analytics/', views.tenant_analytics, name='tenant-analytics'),
    path('dashboard/stats/', views.dashboard_stats, name='dashboard-stats'),
    
    # System Logs
    path('logs/', views.SystemLogListView.as_view(), name='system-log-list'),
    path('logs/create/', views.create_log_entry, name='create-log-entry'),
    
    # System Metrics
    path('metrics/', views.SystemMetricsListView.as_view(), name='system-metrics-list'),
    path('metrics/create/', views.create_metrics_entry, name='create-metrics-entry'),
    
    # Billing Transactions
    path('billing/transactions/', views.BillingTransactionListView.as_view(), name='billing-transaction-list'),
    
    # Feature Flags
    path('feature-flags/', views.FeatureFlagListView.as_view(), name='feature-flag-list'),
    path('feature-flags/<int:pk>/', views.FeatureFlagDetailView.as_view(), name='feature-flag-detail'),
    
    # Admin Audit Logs
    path('audit-logs/', views.AdminAuditLogListView.as_view(), name='admin-audit-log-list'),
    
    # Stripe Webhooks
    path('stripe/webhook/', views.stripe_webhook, name='stripe-webhook'),
]

# Include router URLs
urlpatterns += router.urls
