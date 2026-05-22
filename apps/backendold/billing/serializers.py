from rest_framework import serializers
from .models import (
    SubscriptionPlan, TenantSubscription, BillingTransaction, 
    Commission, UsageMetrics, SystemAnalytics, BillingWebhook
)
from tenants.models import Tenant


class SubscriptionPlanSerializer(serializers.ModelSerializer):
    """Serializer for SubscriptionPlan model"""
    
    annual_price = serializers.ReadOnlyField()
    
    class Meta:
        model = SubscriptionPlan
        fields = [
            'id', 'name', 'plan_type', 'description', 'base_price', 'billing_cycle',
            'max_users', 'max_tenants', 'max_integrations', 'max_reports_per_month',
            'max_data_storage_gb', 'features', 'stripe_price_id', 'stripe_product_id',
            'is_active', 'is_public', 'annual_price', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class TenantSubscriptionSerializer(serializers.ModelSerializer):
    """Serializer for TenantSubscription model"""
    
    is_active = serializers.ReadOnlyField()
    days_until_renewal = serializers.ReadOnlyField()
    plan_name = serializers.CharField(source='plan.name', read_only=True)
    plan_type = serializers.CharField(source='plan.plan_type', read_only=True)
    tenant_name = serializers.CharField(source='tenant.name', read_only=True)
    
    class Meta:
        model = TenantSubscription
        fields = [
            'id', 'tenant', 'tenant_name', 'plan', 'plan_name', 'plan_type',
            'status', 'current_period_start', 'current_period_end',
            'stripe_subscription_id', 'stripe_customer_id', 'current_usage',
            'next_billing_date', 'last_billing_date', 'is_active',
            'days_until_renewal', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class BillingTransactionSerializer(serializers.ModelSerializer):
    """Serializer for BillingTransaction model"""
    
    tenant_name = serializers.CharField(source='tenant.name', read_only=True)
    subscription_plan = serializers.CharField(source='subscription.plan.name', read_only=True)
    
    class Meta:
        model = BillingTransaction
        fields = [
            'id', 'tenant', 'tenant_name', 'subscription', 'subscription_plan',
            'transaction_type', 'amount', 'currency', 'status', 'description',
            'metadata', 'stripe_payment_intent_id', 'stripe_invoice_id',
            'transaction_date', 'processed_date'
        ]
        read_only_fields = ['id', 'transaction_date']


class CommissionSerializer(serializers.ModelSerializer):
    """Serializer for Commission model"""
    
    partner_name = serializers.CharField(source='partner_tenant.name', read_only=True)
    client_name = serializers.CharField(source='client_tenant.name', read_only=True)
    
    class Meta:
        model = Commission
        fields = [
            'id', 'partner_tenant', 'partner_name', 'client_tenant', 'client_name',
            'commission_type', 'amount', 'percentage', 'base_amount', 'status',
            'earned_date', 'approved_date', 'paid_date', 'description',
            'reference_transaction', 'metadata'
        ]
        read_only_fields = ['id', 'earned_date']


class UsageMetricsSerializer(serializers.ModelSerializer):
    """Serializer for UsageMetrics model"""
    
    tenant_name = serializers.CharField(source='tenant.name', read_only=True)
    
    class Meta:
        model = UsageMetrics
        fields = [
            'id', 'tenant', 'tenant_name', 'metric_type', 'value', 'unit',
            'period_start', 'period_end', 'recorded_at', 'metadata'
        ]
        read_only_fields = ['id', 'recorded_at']


class SystemAnalyticsSerializer(serializers.ModelSerializer):
    """Serializer for SystemAnalytics model"""
    
    tenant_name = serializers.CharField(source='tenant.name', read_only=True)
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    
    class Meta:
        model = SystemAnalytics
        fields = [
            'id', 'analytics_type', 'event_name', 'event_data', 'tenant',
            'tenant_name', 'user', 'user_name', 'timestamp', 'ip_address',
            'user_agent', 'session_id'
        ]
        read_only_fields = ['id', 'timestamp']


class BillingWebhookSerializer(serializers.ModelSerializer):
    """Serializer for BillingWebhook model"""
    
    class Meta:
        model = BillingWebhook
        fields = [
            'id', 'stripe_event_id', 'event_type', 'event_data',
            'processed', 'processed_at', 'error_message', 'received_at'
        ]
        read_only_fields = ['id', 'received_at']


# Analytics and reporting serializers

class BillingStatsSerializer(serializers.Serializer):
    """Serializer for billing statistics"""
    
    total_revenue = serializers.DecimalField(max_digits=12, decimal_places=2)
    monthly_recurring_revenue = serializers.DecimalField(max_digits=12, decimal_places=2)
    active_subscriptions = serializers.IntegerField()
    churn_rate = serializers.FloatField()
    average_revenue_per_user = serializers.DecimalField(max_digits=10, decimal_places=2)
    total_transactions = serializers.IntegerField()
    successful_transactions = serializers.IntegerField()
    failed_transactions = serializers.IntegerField()


class CommissionStatsSerializer(serializers.Serializer):
    """Serializer for commission statistics"""
    
    total_commissions_paid = serializers.DecimalField(max_digits=12, decimal_places=2)
    pending_commissions = serializers.DecimalField(max_digits=12, decimal_places=2)
    total_partners = serializers.IntegerField()
    active_partners = serializers.IntegerField()
    average_commission_rate = serializers.FloatField()
    top_partner = serializers.CharField()
    top_partner_earnings = serializers.DecimalField(max_digits=10, decimal_places=2)


class UsageStatsSerializer(serializers.Serializer):
    """Serializer for usage statistics"""
    
    total_api_calls = serializers.IntegerField()
    total_reports_generated = serializers.IntegerField()
    total_data_processed = serializers.DecimalField(max_digits=15, decimal_places=2)
    total_storage_used = serializers.DecimalField(max_digits=10, decimal_places=2)
    active_users = serializers.IntegerField()
    active_integrations = serializers.IntegerField()
    average_usage_per_tenant = serializers.DecimalField(max_digits=10, decimal_places=2)


class RevenueTrendSerializer(serializers.Serializer):
    """Serializer for revenue trend data"""
    
    period = serializers.CharField()
    revenue = serializers.DecimalField(max_digits=12, decimal_places=2)
    subscriptions = serializers.IntegerField()
    churn = serializers.IntegerField()
    new_customers = serializers.IntegerField()


class TenantUsageSerializer(serializers.Serializer):
    """Serializer for tenant usage data"""
    
    tenant_id = serializers.UUIDField()
    tenant_name = serializers.CharField()
    plan_name = serializers.CharField()
    current_usage = serializers.DictField()
    usage_percentage = serializers.FloatField()
    overage_amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    last_activity = serializers.DateTimeField()


class PartnerPerformanceSerializer(serializers.Serializer):
    """Serializer for partner performance data"""
    
    partner_id = serializers.UUIDField()
    partner_name = serializers.CharField()
    total_earnings = serializers.DecimalField(max_digits=12, decimal_places=2)
    clients_referred = serializers.IntegerField()
    active_clients = serializers.IntegerField()
    commission_rate = serializers.FloatField()
    last_payment = serializers.DateTimeField()
    performance_score = serializers.FloatField()
