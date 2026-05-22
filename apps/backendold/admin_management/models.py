from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from decimal import Decimal
import json

User = get_user_model()

class SubscriptionPlan(models.Model):
    """Subscription plans for different tiers"""
    PLAN_TYPES = [
        ('basic', 'Basic'),
        ('pro', 'Pro'),
        ('enterprise', 'Enterprise'),
    ]
    
    BILLING_CYCLES = [
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
    ]

    name = models.CharField(max_length=100)
    plan_type = models.CharField(max_length=20, choices=PLAN_TYPES)
    description = models.TextField(blank=True)
    
    # Pricing
    monthly_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    yearly_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    setup_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Stripe Integration
    stripe_price_id_monthly = models.CharField(max_length=100, blank=True)
    stripe_price_id_yearly = models.CharField(max_length=100, blank=True)
    stripe_product_id = models.CharField(max_length=100, blank=True)
    
    # Limits and Features
    max_clients = models.PositiveIntegerField(default=1, help_text="Maximum number of clients allowed")
    max_users_per_client = models.PositiveIntegerField(default=5, help_text="Maximum users per client")
    max_ai_runs_per_month = models.PositiveIntegerField(default=100, help_text="Maximum AI runs per month")
    max_reports_per_month = models.PositiveIntegerField(default=50, help_text="Maximum reports per month")
    max_transactions_per_month = models.PositiveIntegerField(default=1000, help_text="Maximum transactions per month")
    
    # Features
    features = models.JSONField(default=list, help_text="List of features included in this plan")
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False, help_text="Featured plan for marketing")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'admin_subscription_plans'
        ordering = ['monthly_price']

    def __str__(self):
        return f"{self.name} - ${self.monthly_price}/month"

    @property
    def yearly_discount_percentage(self):
        """Calculate yearly discount percentage"""
        if self.monthly_price > 0:
            yearly_equivalent = self.monthly_price * 12
            if self.yearly_price > 0:
                discount = ((yearly_equivalent - self.yearly_price) / yearly_equivalent) * 100
                return round(discount, 1)
        return 0

class TenantSubscription(models.Model):
    """Tenant subscription management"""
    SUBSCRIPTION_STATUS = [
        ('active', 'Active'),
        ('past_due', 'Past Due'),
        ('canceled', 'Canceled'),
        ('unpaid', 'Unpaid'),
        ('trialing', 'Trialing'),
        ('incomplete', 'Incomplete'),
        ('incomplete_expired', 'Incomplete Expired'),
    ]
    
    BILLING_CYCLES = [
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
    ]

    tenant = models.OneToOneField('tenants.Tenant', on_delete=models.CASCADE, related_name='admin_subscription')
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.PROTECT, related_name='subscriptions')
    
    # Stripe Integration
    stripe_customer_id = models.CharField(max_length=100, blank=True)
    stripe_subscription_id = models.CharField(max_length=100, blank=True)
    stripe_payment_method_id = models.CharField(max_length=100, blank=True)
    
    # Subscription Details
    status = models.CharField(max_length=20, choices=SUBSCRIPTION_STATUS, default='active')
    billing_cycle = models.CharField(max_length=10, choices=BILLING_CYCLES, default='monthly')
    current_period_start = models.DateTimeField()
    current_period_end = models.DateTimeField()
    cancel_at_period_end = models.BooleanField(default=False)
    canceled_at = models.DateTimeField(null=True, blank=True)
    
    # Pricing
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='USD')
    
    # Trial
    trial_start = models.DateTimeField(null=True, blank=True)
    trial_end = models.DateTimeField(null=True, blank=True)
    
    # Usage Tracking
    current_period_transactions = models.PositiveIntegerField(default=0)
    current_period_ai_runs = models.PositiveIntegerField(default=0)
    current_period_reports = models.PositiveIntegerField(default=0)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'admin_tenant_subscriptions'

    def __str__(self):
        return f"{self.tenant.name} - {self.plan.name}"

    @property
    def is_trial_active(self):
        """Check if trial is currently active"""
        if self.trial_start and self.trial_end:
            now = timezone.now()
            return self.trial_start <= now <= self.trial_end
        return False

    @property
    def days_remaining(self):
        """Calculate days remaining in current period"""
        now = timezone.now()
        if self.current_period_end > now:
            return (self.current_period_end - now).days
        return 0

    def is_within_limits(self, resource_type: str, count: int = 1) -> bool:
        """Check if tenant is within plan limits"""
        if resource_type == 'clients':
            return self.tenant.clients.count() + count <= self.plan.max_clients
        elif resource_type == 'ai_runs':
            return self.current_period_ai_runs + count <= self.plan.max_ai_runs_per_month
        elif resource_type == 'reports':
            return self.current_period_reports + count <= self.plan.max_reports_per_month
        elif resource_type == 'transactions':
            return self.current_period_transactions + count <= self.plan.max_transactions_per_month
        return True

class UsageAnalytics(models.Model):
    """Usage analytics tracking"""
    RESOURCE_TYPES = [
        ('transactions', 'Transactions'),
        ('ai_runs', 'AI Runs'),
        ('reports', 'Reports'),
        ('api_calls', 'API Calls'),
        ('storage', 'Storage'),
    ]

    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='usage_analytics')
    resource_type = models.CharField(max_length=20, choices=RESOURCE_TYPES)
    count = models.PositiveIntegerField(default=1)
    
    # Additional metadata
    metadata = models.JSONField(default=dict, help_text="Additional usage metadata")
    
    # Timestamp
    recorded_at = models.DateTimeField(auto_now_add=True)
    period_start = models.DateTimeField(help_text="Start of the billing period")
    period_end = models.DateTimeField(help_text="End of the billing period")

    class Meta:
        db_table = 'admin_usage_analytics'
        ordering = ['-recorded_at']
        indexes = [
            models.Index(fields=['tenant', 'resource_type', 'period_start']),
            models.Index(fields=['recorded_at']),
        ]

    def __str__(self):
        return f"{self.tenant.name} - {self.resource_type}: {self.count}"

class SystemLog(models.Model):
    """System logs and monitoring"""
    LOG_LEVELS = [
        ('debug', 'Debug'),
        ('info', 'Info'),
        ('warning', 'Warning'),
        ('error', 'Error'),
        ('critical', 'Critical'),
    ]
    
    LOG_CATEGORIES = [
        ('auth', 'Authentication'),
        ('api', 'API'),
        ('billing', 'Billing'),
        ('system', 'System'),
        ('user', 'User Action'),
        ('admin', 'Admin Action'),
        ('integration', 'Integration'),
    ]

    level = models.CharField(max_length=10, choices=LOG_LEVELS)
    category = models.CharField(max_length=20, choices=LOG_CATEGORIES)
    message = models.TextField()
    
    # Context
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, null=True, blank=True, related_name='system_logs')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='system_logs')
    
    # Additional data
    data = models.JSONField(default=dict, help_text="Additional log data")
    request_id = models.CharField(max_length=100, blank=True, help_text="Request ID for tracing")
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    
    # Timestamp
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'admin_system_logs'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['level', 'timestamp']),
            models.Index(fields=['category', 'timestamp']),
            models.Index(fields=['tenant', 'timestamp']),
            models.Index(fields=['timestamp']),
        ]

    def __str__(self):
        return f"[{self.level.upper()}] {self.category}: {self.message[:50]}..."

class BillingTransaction(models.Model):
    """Billing transactions and payments"""
    TRANSACTION_TYPES = [
        ('subscription', 'Subscription'),
        ('setup_fee', 'Setup Fee'),
        ('usage', 'Usage'),
        ('refund', 'Refund'),
        ('adjustment', 'Adjustment'),
    ]
    
    TRANSACTION_STATUS = [
        ('pending', 'Pending'),
        ('succeeded', 'Succeeded'),
        ('failed', 'Failed'),
        ('canceled', 'Canceled'),
        ('refunded', 'Refunded'),
    ]

    tenant_subscription = models.ForeignKey(TenantSubscription, on_delete=models.CASCADE, related_name='billing_transactions')
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    status = models.CharField(max_length=20, choices=TRANSACTION_STATUS, default='pending')
    
    # Stripe Integration
    stripe_charge_id = models.CharField(max_length=100, blank=True)
    stripe_invoice_id = models.CharField(max_length=100, blank=True)
    stripe_payment_intent_id = models.CharField(max_length=100, blank=True)
    
    # Amount and Currency
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='USD')
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Description and Metadata
    description = models.TextField()
    metadata = models.JSONField(default=dict)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'admin_billing_transactions'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.tenant_subscription.tenant.name} - {self.transaction_type}: ${self.total_amount}"

    def save(self, *args, **kwargs):
        # Calculate total amount including tax
        self.total_amount = self.amount + self.tax_amount
        super().save(*args, **kwargs)

class SystemMetrics(models.Model):
    """System performance metrics"""
    METRIC_TYPES = [
        ('cpu_usage', 'CPU Usage'),
        ('memory_usage', 'Memory Usage'),
        ('disk_usage', 'Disk Usage'),
        ('database_connections', 'Database Connections'),
        ('api_response_time', 'API Response Time'),
        ('error_rate', 'Error Rate'),
        ('active_users', 'Active Users'),
        ('requests_per_minute', 'Requests per Minute'),
    ]

    metric_type = models.CharField(max_length=30, choices=METRIC_TYPES)
    value = models.FloatField()
    unit = models.CharField(max_length=20, default='%')
    
    # Additional metadata
    metadata = models.JSONField(default=dict)
    
    # Timestamp
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'admin_system_metrics'
        ordering = ['-recorded_at']
        indexes = [
            models.Index(fields=['metric_type', 'recorded_at']),
            models.Index(fields=['recorded_at']),
        ]

    def __str__(self):
        return f"{self.metric_type}: {self.value}{self.unit}"

class FeatureFlag(models.Model):
    """Feature flags for tenant-specific features"""
    FEATURE_TYPES = [
        ('ai_features', 'AI Features'),
        ('advanced_reporting', 'Advanced Reporting'),
        ('api_access', 'API Access'),
        ('white_labeling', 'White Labeling'),
        ('custom_integrations', 'Custom Integrations'),
        ('priority_support', 'Priority Support'),
    ]

    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='feature_flags')
    feature_type = models.CharField(max_length=30, choices=FEATURE_TYPES)
    is_enabled = models.BooleanField(default=False)
    
    # Configuration
    configuration = models.JSONField(default=dict, help_text="Feature-specific configuration")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'admin_feature_flags'
        unique_together = ['tenant', 'feature_type']

    def __str__(self):
        return f"{self.tenant.name} - {self.feature_type}: {'Enabled' if self.is_enabled else 'Disabled'}"

class AdminAuditLog(models.Model):
    """Admin action audit logs"""
    ACTION_TYPES = [
        ('create', 'Create'),
        ('update', 'Update'),
        ('delete', 'Delete'),
        ('login', 'Login'),
        ('logout', 'Logout'),
        ('permission_change', 'Permission Change'),
        ('subscription_change', 'Subscription Change'),
        ('feature_toggle', 'Feature Toggle'),
    ]

    admin_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='admin_audit_logs')
    action_type = models.CharField(max_length=20, choices=ACTION_TYPES)
    resource_type = models.CharField(max_length=50, help_text="Type of resource affected")
    resource_id = models.CharField(max_length=100, blank=True, help_text="ID of the resource")
    
    # Description and metadata
    description = models.TextField()
    old_values = models.JSONField(default=dict, help_text="Previous values before change")
    new_values = models.JSONField(default=dict, help_text="New values after change")
    
    # Context
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField()
    
    # Timestamp
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'admin_audit_logs'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.admin_user.email} - {self.action_type} {self.resource_type}"
