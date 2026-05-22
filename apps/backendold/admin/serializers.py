from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    SubscriptionPlan, TenantSubscription, UsageAnalytics, SystemLog,
    BillingTransaction, SystemMetrics, FeatureFlag, AdminAuditLog
)

User = get_user_model()

class SubscriptionPlanSerializer(serializers.ModelSerializer):
    """Serializer for subscription plans"""
    yearly_discount_percentage = serializers.ReadOnlyField()
    plan_type_display = serializers.CharField(source='get_plan_type_display', read_only=True)
    
    class Meta:
        model = SubscriptionPlan
        fields = [
            'id', 'name', 'plan_type', 'plan_type_display', 'description',
            'monthly_price', 'yearly_price', 'setup_fee', 'yearly_discount_percentage',
            'stripe_price_id_monthly', 'stripe_price_id_yearly', 'stripe_product_id',
            'max_clients', 'max_users_per_client', 'max_ai_runs_per_month',
            'max_reports_per_month', 'max_transactions_per_month',
            'features', 'is_active', 'is_featured', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

class TenantSubscriptionSerializer(serializers.ModelSerializer):
    """Serializer for tenant subscriptions"""
    tenant_name = serializers.CharField(source='tenant.name', read_only=True)
    plan_name = serializers.CharField(source='plan.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    billing_cycle_display = serializers.CharField(source='get_billing_cycle_display', read_only=True)
    days_remaining = serializers.ReadOnlyField()
    is_trial_active = serializers.ReadOnlyField()
    
    class Meta:
        model = TenantSubscription
        fields = [
            'id', 'tenant', 'tenant_name', 'plan', 'plan_name',
            'stripe_customer_id', 'stripe_subscription_id', 'stripe_payment_method_id',
            'status', 'status_display', 'billing_cycle', 'billing_cycle_display',
            'current_period_start', 'current_period_end', 'cancel_at_period_end',
            'canceled_at', 'amount', 'currency', 'trial_start', 'trial_end',
            'is_trial_active', 'days_remaining',
            'current_period_transactions', 'current_period_ai_runs', 'current_period_reports',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'tenant_name', 'plan_name', 'created_at', 'updated_at']

class UsageAnalyticsSerializer(serializers.ModelSerializer):
    """Serializer for usage analytics"""
    tenant_name = serializers.CharField(source='tenant.name', read_only=True)
    resource_type_display = serializers.CharField(source='get_resource_type_display', read_only=True)
    
    class Meta:
        model = UsageAnalytics
        fields = [
            'id', 'tenant', 'tenant_name', 'resource_type', 'resource_type_display',
            'count', 'metadata', 'recorded_at', 'period_start', 'period_end'
        ]
        read_only_fields = ['id', 'tenant_name', 'recorded_at']

class SystemLogSerializer(serializers.ModelSerializer):
    """Serializer for system logs"""
    tenant_name = serializers.CharField(source='tenant.name', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    level_display = serializers.CharField(source='get_level_display', read_only=True)
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    
    class Meta:
        model = SystemLog
        fields = [
            'id', 'level', 'level_display', 'category', 'category_display',
            'message', 'tenant', 'tenant_name', 'user', 'user_email',
            'data', 'request_id', 'ip_address', 'user_agent', 'timestamp'
        ]
        read_only_fields = ['id', 'tenant_name', 'user_email', 'timestamp']

class BillingTransactionSerializer(serializers.ModelSerializer):
    """Serializer for billing transactions"""
    tenant_name = serializers.CharField(source='tenant_subscription.tenant.name', read_only=True)
    plan_name = serializers.CharField(source='tenant_subscription.plan.name', read_only=True)
    transaction_type_display = serializers.CharField(source='get_transaction_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = BillingTransaction
        fields = [
            'id', 'tenant_subscription', 'tenant_name', 'plan_name',
            'transaction_type', 'transaction_type_display', 'status', 'status_display',
            'stripe_charge_id', 'stripe_invoice_id', 'stripe_payment_intent_id',
            'amount', 'currency', 'tax_amount', 'total_amount',
            'description', 'metadata', 'created_at', 'processed_at'
        ]
        read_only_fields = ['id', 'tenant_name', 'plan_name', 'created_at']

class SystemMetricsSerializer(serializers.ModelSerializer):
    """Serializer for system metrics"""
    metric_type_display = serializers.CharField(source='get_metric_type_display', read_only=True)
    
    class Meta:
        model = SystemMetrics
        fields = [
            'id', 'metric_type', 'metric_type_display', 'value', 'unit',
            'metadata', 'recorded_at'
        ]
        read_only_fields = ['id', 'recorded_at']

class FeatureFlagSerializer(serializers.ModelSerializer):
    """Serializer for feature flags"""
    tenant_name = serializers.CharField(source='tenant.name', read_only=True)
    feature_type_display = serializers.CharField(source='get_feature_type_display', read_only=True)
    
    class Meta:
        model = FeatureFlag
        fields = [
            'id', 'tenant', 'tenant_name', 'feature_type', 'feature_type_display',
            'is_enabled', 'configuration', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'tenant_name', 'created_at', 'updated_at']

class AdminAuditLogSerializer(serializers.ModelSerializer):
    """Serializer for admin audit logs"""
    admin_email = serializers.CharField(source='admin_user.email', read_only=True)
    action_type_display = serializers.CharField(source='get_action_type_display', read_only=True)
    
    class Meta:
        model = AdminAuditLog
        fields = [
            'id', 'admin_user', 'admin_email', 'action_type', 'action_type_display',
            'resource_type', 'resource_id', 'description', 'old_values', 'new_values',
            'ip_address', 'user_agent', 'created_at'
        ]
        read_only_fields = ['id', 'admin_email', 'created_at']

# Request/Response Serializers
class CreateSubscriptionRequestSerializer(serializers.Serializer):
    """Serializer for creating subscription requests"""
    plan_id = serializers.IntegerField()
    payment_method_id = serializers.CharField()
    billing_cycle = serializers.ChoiceField(choices=['monthly', 'yearly'], default='monthly')

class UpdateSubscriptionRequestSerializer(serializers.Serializer):
    """Serializer for updating subscription requests"""
    plan_id = serializers.IntegerField()

class CancelSubscriptionRequestSerializer(serializers.Serializer):
    """Serializer for canceling subscription requests"""
    cancel_at_period_end = serializers.BooleanField(default=True)

class UsageTrackingRequestSerializer(serializers.Serializer):
    """Serializer for usage tracking requests"""
    resource_type = serializers.ChoiceField(choices=[
        ('transactions', 'Transactions'),
        ('ai_runs', 'AI Runs'),
        ('reports', 'Reports'),
        ('api_calls', 'API Calls'),
        ('storage', 'Storage'),
    ])
    count = serializers.IntegerField(min_value=1, default=1)
    metadata = serializers.JSONField(default=dict)

class UsageSummaryResponseSerializer(serializers.Serializer):
    """Serializer for usage summary responses"""
    tenant_id = serializers.IntegerField()
    tenant_name = serializers.CharField()
    usage_summary = serializers.JSONField()
    billing_info = serializers.JSONField()
    system_logs = serializers.ListField(child=serializers.JSONField())
    performance_metrics = serializers.JSONField()
    generated_at = serializers.DateTimeField()

class SystemAnalyticsResponseSerializer(serializers.Serializer):
    """Serializer for system analytics responses"""
    period = serializers.JSONField()
    total_usage = serializers.ListField(child=serializers.JSONField())
    active_tenants = serializers.IntegerField()
    subscription_stats = serializers.JSONField()
    system_metrics = serializers.JSONField()
    generated_at = serializers.DateTimeField()

class UsageLimitsResponseSerializer(serializers.Serializer):
    """Serializer for usage limits responses"""
    within_limits = serializers.BooleanField()
    message = serializers.CharField()
    current_usage = serializers.IntegerField()
    requested_count = serializers.IntegerField()
    limit = serializers.IntegerField()
    remaining = serializers.IntegerField()
    usage_percentage = serializers.FloatField()

class UsageTrendsResponseSerializer(serializers.Serializer):
    """Serializer for usage trends responses"""
    resource_type = serializers.CharField()
    trends = serializers.ListField(child=serializers.JSONField())
    period_days = serializers.IntegerField()

class PaymentMethodSerializer(serializers.Serializer):
    """Serializer for payment method information"""
    id = serializers.CharField()
    type = serializers.CharField()
    card = serializers.JSONField()

class StripeWebhookSerializer(serializers.Serializer):
    """Serializer for Stripe webhook data"""
    payload = serializers.CharField()
    signature = serializers.CharField()

class CreatePaymentIntentRequestSerializer(serializers.Serializer):
    """Serializer for creating payment intent requests"""
    amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    currency = serializers.CharField(max_length=3, default='USD')
    description = serializers.CharField(required=False)

class LogEntrySerializer(serializers.Serializer):
    """Serializer for log entries"""
    level = serializers.ChoiceField(choices=[
        ('debug', 'Debug'),
        ('info', 'Info'),
        ('warning', 'Warning'),
        ('error', 'Error'),
        ('critical', 'Critical'),
    ])
    category = serializers.ChoiceField(choices=[
        ('auth', 'Authentication'),
        ('api', 'API'),
        ('billing', 'Billing'),
        ('system', 'System'),
        ('user', 'User Action'),
        ('admin', 'Admin Action'),
        ('integration', 'Integration'),
    ])
    message = serializers.CharField()
    data = serializers.JSONField(default=dict)
    request_id = serializers.CharField(required=False)
    ip_address = serializers.IPAddressField(required=False)
    user_agent = serializers.CharField(required=False)

class MetricsEntrySerializer(serializers.Serializer):
    """Serializer for metrics entries"""
    metric_type = serializers.ChoiceField(choices=[
        ('cpu_usage', 'CPU Usage'),
        ('memory_usage', 'Memory Usage'),
        ('disk_usage', 'Disk Usage'),
        ('database_connections', 'Database Connections'),
        ('api_response_time', 'API Response Time'),
        ('error_rate', 'Error Rate'),
        ('active_users', 'Active Users'),
        ('requests_per_minute', 'Requests per Minute'),
    ])
    value = serializers.FloatField()
    unit = serializers.CharField(max_length=20, default='%')
    metadata = serializers.JSONField(default=dict)

class DashboardStatsSerializer(serializers.Serializer):
    """Serializer for dashboard statistics"""
    total_tenants = serializers.IntegerField()
    active_subscriptions = serializers.IntegerField()
    total_revenue = serializers.DecimalField(max_digits=12, decimal_places=2)
    monthly_revenue = serializers.DecimalField(max_digits=12, decimal_places=2)
    total_transactions = serializers.IntegerField()
    total_ai_runs = serializers.IntegerField()
    total_reports = serializers.IntegerField()
    system_health_score = serializers.FloatField()
    active_users = serializers.IntegerField()
    error_rate = serializers.FloatField()
    avg_response_time = serializers.FloatField()
