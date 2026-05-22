from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
import uuid

User = get_user_model()


class Tenant(models.Model):
    """
    Multi-tenant organization model with hierarchical structure
    """
    TENANT_TYPE_CHOICES = [
        ('partner', 'Partner'),
        ('firm', 'Firm'),
        ('client', 'Client'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('suspended', 'Suspended'),
        ('trial', 'Trial'),
        ('cancelled', 'Cancelled'),
    ]
    
    SUBSCRIPTION_PLAN_CHOICES = [
        ('basic', 'Basic'),
        ('professional', 'Professional'),
        ('enterprise', 'Enterprise'),
        ('custom', 'Custom'),
    ]
    
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=200)
    type = models.CharField(max_length=20, choices=TENANT_TYPE_CHOICES, default='client')
    logo = models.ImageField(upload_to='tenant_logos/', blank=True, null=True)
    subscription_plan = models.CharField(max_length=20, choices=SUBSCRIPTION_PLAN_CHOICES, default='basic')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='trial')
    
    # Hierarchical relationships
    parent_tenant = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='child_tenants')
    
    # Contact information
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    website = models.URLField(blank=True)
    
    # Address
    address_line1 = models.CharField(max_length=255, blank=True)
    address_line2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=100, blank=True)
    
    # Subscription details
    max_users = models.PositiveIntegerField(default=5)
    max_data_volume = models.BigIntegerField(default=1000000)  # in bytes
    
    # Settings
    settings = models.JSONField(default=dict, help_text="Tenant-specific settings")
    features = models.JSONField(default=list, help_text="Enabled features")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    trial_ends_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'tenants'
        verbose_name = 'Tenant'
        verbose_name_plural = 'Tenants'
    
    def __str__(self):
        return f"{self.name} ({self.get_type_display()})"
    
    def is_trial_expired(self):
        if self.trial_ends_at:
            return timezone.now() > self.trial_ends_at
        return False
    
    def get_root_tenant(self):
        """Get the root tenant (Partner) in the hierarchy"""
        if self.type == 'partner':
            return self
        elif self.parent_tenant:
            return self.parent_tenant.get_root_tenant()
        return None
    
    def get_all_child_tenants(self):
        """Get all child tenants recursively"""
        children = list(self.child_tenants.all())
        for child in self.child_tenants.all():
            children.extend(child.get_all_child_tenants())
        return children
    
    def can_manage_tenant(self, target_tenant):
        """Check if this tenant can manage the target tenant"""
        if self == target_tenant:
            return True
        return target_tenant in self.get_all_child_tenants()
    
    def get_tenant_hierarchy(self):
        """Get the full tenant hierarchy path"""
        hierarchy = [self]
        current = self.parent_tenant
        while current:
            hierarchy.insert(0, current)
            current = current.parent_tenant
        return hierarchy


class TenantUser(models.Model):
    """
    Many-to-many relationship between users and tenants with roles
    """
    ROLE_CHOICES = [
        ('superadmin', 'SuperAdmin'),
        ('partneradmin', 'PartnerAdmin'),
        ('firmadmin', 'FirmAdmin'),
        ('clientuser', 'ClientUser'),
    ]
    
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='tenant_users')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tenant_memberships')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='member')
    is_active = models.BooleanField(default=True)
    joined_at = models.DateTimeField(auto_now_add=True)
    invited_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='invited_users')
    
    class Meta:
        db_table = 'tenant_users'
        unique_together = ['tenant', 'user']
        verbose_name = 'Tenant User'
        verbose_name_plural = 'Tenant Users'
        indexes = [
            models.Index(fields=['user', 'tenant']),
            models.Index(fields=['is_active']),
            models.Index(fields=['role']),
            models.Index(fields=['tenant', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.user.email} - {self.tenant.name} ({self.role})"


class TenantInvitation(models.Model):
    """
    Invitations for users to join tenants
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('declined', 'Declined'),
        ('expired', 'Expired'),
    ]
    
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='invitations')
    email = models.EmailField()
    role = models.CharField(max_length=20, choices=TenantUser.ROLE_CHOICES, default='member')
    invited_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_invitations')
    token = models.CharField(max_length=100, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    message = models.TextField(blank=True)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'tenant_invitations'
        verbose_name = 'Tenant Invitation'
        verbose_name_plural = 'Tenant Invitations'
    
    def __str__(self):
        return f"{self.email} - {self.tenant.name}"
    
    def is_expired(self):
        return timezone.now() > self.expires_at


class TenantSettings(models.Model):
    """
    Tenant-specific configuration settings
    """
    tenant = models.OneToOneField(Tenant, on_delete=models.CASCADE, related_name='tenant_settings')
    
    # General settings
    timezone = models.CharField(max_length=50, default='UTC')
    currency = models.CharField(max_length=3, default='USD')
    date_format = models.CharField(max_length=20, default='YYYY-MM-DD')
    language = models.CharField(max_length=10, default='en')
    
    # Security settings
    password_policy = models.JSONField(default=dict)
    session_timeout = models.PositiveIntegerField(default=30)  # minutes
    two_factor_required = models.BooleanField(default=False)
    
    # Notification settings
    email_notifications = models.BooleanField(default=True)
    sms_notifications = models.BooleanField(default=False)
    notification_preferences = models.JSONField(default=dict)
    
    # Integration settings
    webhook_url = models.URLField(blank=True)
    api_rate_limit = models.PositiveIntegerField(default=1000)  # requests per hour
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'tenant_settings'
        verbose_name = 'Tenant Settings'
        verbose_name_plural = 'Tenant Settings'
    
    def __str__(self):
        return f"{self.tenant.name} - Settings"


class Partner(models.Model):
    """
    Partner model for commission tracking and management
    """
    COMMISSION_TYPE_CHOICES = [
        ('percentage', 'Percentage'),
        ('fixed_fee', 'Fixed Fee'),
        ('hybrid', 'Hybrid (Percentage + Fixed Fee)'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('suspended', 'Suspended'),
        ('terminated', 'Terminated'),
    ]
    
    # Basic information
    id = models.BigAutoField(primary_key=True)
    tenant = models.OneToOneField(Tenant, on_delete=models.CASCADE, related_name='partner_profile')
    partner_code = models.CharField(max_length=20, unique=True, help_text="Unique partner identifier")
    
    # Commission rules
    commission_type = models.CharField(max_length=20, choices=COMMISSION_TYPE_CHOICES, default='percentage')
    commission_percentage = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00')), MaxValueValidator(Decimal('100.00'))],
        help_text="Commission percentage (0-100)"
    )
    fixed_fee_amount = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Fixed fee amount per subscription"
    )
    minimum_commission = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Minimum commission per subscription"
    )
    maximum_commission = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=Decimal('10000.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Maximum commission per subscription"
    )
    
    # Partner status and settings
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    is_approved = models.BooleanField(default=False)
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_partners')
    approved_at = models.DateTimeField(null=True, blank=True)
    
    # Performance tracking
    total_revenue_generated = models.DecimalField(max_digits=15, decimal_places=2, default=Decimal('0.00'))
    total_commissions_earned = models.DecimalField(max_digits=15, decimal_places=2, default=Decimal('0.00'))
    total_subscriptions_created = models.PositiveIntegerField(default=0)
    
    # Additional settings
    settings = models.JSONField(default=dict, help_text="Partner-specific settings")
    notes = models.TextField(blank=True, help_text="Internal notes about the partner")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'partners'
        verbose_name = 'Partner'
        verbose_name_plural = 'Partners'
    
    def __str__(self):
        return f"{self.tenant.name} ({self.partner_code})"
    
    def calculate_commission(self, subscription_amount):
        """Calculate commission based on partner's commission rules"""
        if self.commission_type == 'percentage':
            commission = subscription_amount * (self.commission_percentage / 100)
        elif self.commission_type == 'fixed_fee':
            commission = self.fixed_fee_amount
        elif self.commission_type == 'hybrid':
            commission = (subscription_amount * (self.commission_percentage / 100)) + self.fixed_fee_amount
        
        # Apply minimum and maximum limits
        commission = max(commission, self.minimum_commission)
        commission = min(commission, self.maximum_commission)
        
        return commission
    
    def get_total_earnings(self):
        """Get total earnings from all time"""
        return PartnerEarning.objects.filter(partner=self).aggregate(
            total=models.Sum('commission_amount')
        )['total'] or Decimal('0.00')
    
    def get_monthly_earnings(self, year, month):
        """Get earnings for a specific month"""
        return PartnerEarning.objects.filter(
            partner=self,
            created_at__year=year,
            created_at__month=month
        ).aggregate(
            total=models.Sum('commission_amount')
        )['total'] or Decimal('0.00')


class PartnerSubscription(models.Model):
    """
    Track subscriptions created under each partner
    """
    id = models.BigAutoField(primary_key=True)
    partner = models.ForeignKey(Partner, on_delete=models.CASCADE, related_name='created_subscriptions')
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='partner_subscription')
    
    # Subscription details
    subscription_plan = models.CharField(max_length=20, choices=Tenant.SUBSCRIPTION_PLAN_CHOICES)
    subscription_amount = models.DecimalField(max_digits=10, decimal_places=2)
    billing_cycle = models.CharField(max_length=20, choices=[
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
        ('annually', 'Annually'),
    ], default='monthly')
    
    # Commission details
    commission_amount = models.DecimalField(max_digits=10, decimal_places=2)
    commission_percentage = models.DecimalField(max_digits=5, decimal_places=2)
    commission_type = models.CharField(max_length=20, choices=Partner.COMMISSION_TYPE_CHOICES)
    
    # Status tracking
    status = models.CharField(max_length=20, choices=Tenant.STATUS_CHOICES, default='active')
    is_commission_paid = models.BooleanField(default=False)
    commission_paid_at = models.DateTimeField(null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    subscription_start_date = models.DateTimeField()
    subscription_end_date = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'partner_subscriptions'
        verbose_name = 'Partner Subscription'
        verbose_name_plural = 'Partner Subscriptions'
    
    def __str__(self):
        return f"{self.tenant.name} - {self.subscription_plan} ({self.partner.partner_code})"


class PartnerEarning(models.Model):
    """
    Partner earnings ledger for commission tracking
    """
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
    ]
    
    id = models.BigAutoField(primary_key=True)
    partner = models.ForeignKey(Partner, on_delete=models.CASCADE, related_name='earnings')
    partner_subscription = models.ForeignKey(PartnerSubscription, on_delete=models.CASCADE, related_name='earnings')
    
    # Earning details
    commission_amount = models.DecimalField(max_digits=10, decimal_places=2)
    base_amount = models.DecimalField(max_digits=10, decimal_places=2, help_text="Subscription amount that commission was calculated on")
    commission_rate = models.DecimalField(max_digits=5, decimal_places=2, help_text="Commission rate used")
    
    # Payment tracking
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    payment_reference = models.CharField(max_length=100, blank=True)
    payment_date = models.DateTimeField(null=True, blank=True)
    payment_method = models.CharField(max_length=50, blank=True)
    
    # Additional details
    description = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    earned_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        db_table = 'partner_earnings'
        verbose_name = 'Partner Earning'
        verbose_name_plural = 'Partner Earnings'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.partner.tenant.name} - ${self.commission_amount} ({self.get_payment_status_display()})"


class PartnerCommissionReport(models.Model):
    """
    Monthly commission reports for partners
    """
    REPORT_STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('generated', 'Generated'),
        ('sent', 'Sent'),
        ('paid', 'Paid'),
    ]
    
    id = models.BigAutoField(primary_key=True)
    partner = models.ForeignKey(Partner, on_delete=models.CASCADE, related_name='commission_reports')
    
    # Report period
    report_year = models.PositiveIntegerField()
    report_month = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(12)])
    
    # Report data
    total_subscriptions = models.PositiveIntegerField(default=0)
    total_revenue = models.DecimalField(max_digits=15, decimal_places=2, default=Decimal('0.00'))
    total_commissions = models.DecimalField(max_digits=15, decimal_places=2, default=Decimal('0.00'))
    total_commissions_paid = models.DecimalField(max_digits=15, decimal_places=2, default=Decimal('0.00'))
    total_commissions_pending = models.DecimalField(max_digits=15, decimal_places=2, default=Decimal('0.00'))
    
    # Report status
    status = models.CharField(max_length=20, choices=REPORT_STATUS_CHOICES, default='draft')
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='generated_reports')
    generated_at = models.DateTimeField(null=True, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    
    # Report content
    report_data = models.JSONField(default=dict, help_text="Detailed report data")
    pdf_file = models.FileField(upload_to='partner_reports/', blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'partner_commission_reports'
        verbose_name = 'Partner Commission Report'
        verbose_name_plural = 'Partner Commission Reports'
        unique_together = ['partner', 'report_year', 'report_month']
        ordering = ['-report_year', '-report_month']
    
    def __str__(self):
        return f"{self.partner.tenant.name} - {self.report_year}-{self.report_month:02d}"
    
    def get_period_display(self):
        """Get human-readable period display"""
        from datetime import datetime
        return datetime(self.report_year, self.report_month, 1).strftime('%B %Y')
    
    def get_outstanding_amount(self):
        """Get outstanding commission amount"""
        return self.total_commissions - self.total_commissions_paid