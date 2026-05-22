from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from tenants.models import Tenant
import uuid
from decimal import Decimal

User = get_user_model()


class SubscriptionPlan(models.Model):
    """Subscription plans for tenants"""
    
    PLAN_TYPES = [
        ('basic', 'Basic'),
        ('professional', 'Professional'),
        ('enterprise', 'Enterprise'),
        ('custom', 'Custom'),
    ]
    
    BILLING_CYCLES = [
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
        ('yearly', 'Yearly'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    plan_type = models.CharField(max_length=20, choices=PLAN_TYPES)
    description = models.TextField(blank=True)
    
    # Pricing
    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    billing_cycle = models.CharField(max_length=20, choices=BILLING_CYCLES, default='monthly')
    
    # Features and limits
    max_users = models.IntegerField(default=5)
    max_tenants = models.IntegerField(default=1)
    max_integrations = models.IntegerField(default=10)
    max_reports_per_month = models.IntegerField(default=100)
    max_data_storage_gb = models.IntegerField(default=10)
    
    # Features
    features = models.JSONField(default=dict, blank=True)
    
    # Stripe integration
    stripe_price_id = models.CharField(max_length=255, blank=True, null=True)
    stripe_product_id = models.CharField(max_length=255, blank=True, null=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    is_public = models.BooleanField(default=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['base_price']
    
    def __str__(self):
        return f"{self.name} ({self.plan_type})"
    
    @property
    def annual_price(self):
        if self.billing_cycle == 'yearly':
            return self.base_price
        elif self.billing_cycle == 'quarterly':
            return self.base_price * 4
        else:  # monthly
            return self.base_price * 12


class TenantSubscription(models.Model):
    """Tenant subscription management"""
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('cancelled', 'Cancelled'),
        ('past_due', 'Past Due'),
        ('unpaid', 'Unpaid'),
        ('trialing', 'Trialing'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.OneToOneField(Tenant, on_delete=models.CASCADE, related_name='subscription')
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.PROTECT, related_name='subscriptions')
    
    # Subscription details
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    current_period_start = models.DateTimeField()
    current_period_end = models.DateTimeField()
    
    # Stripe integration
    stripe_subscription_id = models.CharField(max_length=255, blank=True, null=True)
    stripe_customer_id = models.CharField(max_length=255, blank=True, null=True)
    
    # Usage tracking
    current_usage = models.JSONField(default=dict, blank=True)
    
    # Billing
    next_billing_date = models.DateTimeField(blank=True, null=True)
    last_billing_date = models.DateTimeField(blank=True, null=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.tenant.name} - {self.plan.name}"
    
    @property
    def is_active(self):
        return self.status in ['active', 'trialing']
    
    @property
    def days_until_renewal(self):
        if self.current_period_end:
            delta = self.current_period_end - timezone.now()
            return delta.days
        return 0


class BillingTransaction(models.Model):
    """Billing transactions and invoices"""
    
    TRANSACTION_TYPES = [
        ('subscription', 'Subscription'),
        ('usage', 'Usage'),
        ('commission', 'Commission'),
        ('refund', 'Refund'),
        ('credit', 'Credit'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='billing_transactions')
    subscription = models.ForeignKey(TenantSubscription, on_delete=models.CASCADE, related_name='transactions')
    
    # Transaction details
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='USD')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Description
    description = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)
    
    # Stripe integration
    stripe_payment_intent_id = models.CharField(max_length=255, blank=True, null=True)
    stripe_invoice_id = models.CharField(max_length=255, blank=True, null=True)
    
    # Dates
    transaction_date = models.DateTimeField(auto_now_add=True)
    processed_date = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        ordering = ['-transaction_date']
    
    def __str__(self):
        return f"{self.tenant.name} - {self.transaction_type} - ${self.amount}"


class Commission(models.Model):
    """Commission tracking for partners/resellers"""
    
    COMMISSION_TYPES = [
        ('recurring', 'Recurring'),
        ('one_time', 'One-time'),
        ('bonus', 'Bonus'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('paid', 'Paid'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    partner_tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='commissions_earned')
    client_tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='commissions_paid')
    
    # Commission details
    commission_type = models.CharField(max_length=20, choices=COMMISSION_TYPES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    percentage = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    base_amount = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    
    # Status and dates
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    earned_date = models.DateTimeField(auto_now_add=True)
    approved_date = models.DateTimeField(blank=True, null=True)
    paid_date = models.DateTimeField(blank=True, null=True)
    
    # Description
    description = models.TextField()
    reference_transaction = models.ForeignKey(
        BillingTransaction, 
        on_delete=models.SET_NULL, 
        blank=True, 
        null=True,
        related_name='commissions'
    )
    
    # Metadata
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        ordering = ['-earned_date']
    
    def __str__(self):
        return f"{self.partner_tenant.name} - ${self.amount} - {self.commission_type}"


class UsageMetrics(models.Model):
    """Usage metrics for analytics and billing"""
    
    METRIC_TYPES = [
        ('api_calls', 'API Calls'),
        ('reports_generated', 'Reports Generated'),
        ('data_processed', 'Data Processed'),
        ('storage_used', 'Storage Used'),
        ('users_active', 'Active Users'),
        ('integrations_synced', 'Integrations Synced'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='usage_metrics')
    
    # Metric details
    metric_type = models.CharField(max_length=30, choices=METRIC_TYPES)
    value = models.DecimalField(max_digits=15, decimal_places=2)
    unit = models.CharField(max_length=20, default='count')
    
    # Time period
    period_start = models.DateTimeField()
    period_end = models.DateTimeField()
    recorded_at = models.DateTimeField(auto_now_add=True)
    
    # Additional data
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        ordering = ['-recorded_at']
        unique_together = ['tenant', 'metric_type', 'period_start', 'period_end']
    
    def __str__(self):
        return f"{self.tenant.name} - {self.metric_type} - {self.value}"


class SystemAnalytics(models.Model):
    """System-wide analytics and logs"""
    
    ANALYTICS_TYPES = [
        ('user_activity', 'User Activity'),
        ('system_performance', 'System Performance'),
        ('error_logs', 'Error Logs'),
        ('security_events', 'Security Events'),
        ('api_usage', 'API Usage'),
        ('feature_usage', 'Feature Usage'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    analytics_type = models.CharField(max_length=30, choices=ANALYTICS_TYPES)
    
    # Event details
    event_name = models.CharField(max_length=255)
    event_data = models.JSONField(default=dict)
    
    # Context
    tenant = models.ForeignKey(Tenant, on_delete=models.SET_NULL, blank=True, null=True, related_name='analytics')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True, related_name='analytics')
    
    # Timing
    timestamp = models.DateTimeField(auto_now_add=True)
    
    # Additional metadata
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True)
    session_id = models.CharField(max_length=255, blank=True)
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['analytics_type', 'timestamp']),
            models.Index(fields=['tenant', 'timestamp']),
            models.Index(fields=['user', 'timestamp']),
        ]
    
    def __str__(self):
        return f"{self.analytics_type} - {self.event_name} - {self.timestamp}"


class BillingWebhook(models.Model):
    """Webhook events from Stripe"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    stripe_event_id = models.CharField(max_length=255, unique=True)
    event_type = models.CharField(max_length=100)
    event_data = models.JSONField()
    
    # Processing status
    processed = models.BooleanField(default=False)
    processed_at = models.DateTimeField(blank=True, null=True)
    error_message = models.TextField(blank=True)
    
    # Timestamps
    received_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-received_at']
    
    def __str__(self):
        return f"{self.event_type} - {self.stripe_event_id}"
