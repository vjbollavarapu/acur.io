from rest_framework import serializers
from .models import (
    Tenant, TenantUser, TenantInvitation, TenantSettings,
    Partner, PartnerSubscription, PartnerEarning, PartnerCommissionReport
)
from django.utils import timezone
from decimal import Decimal


class TenantSerializer(serializers.ModelSerializer):
    user_count = serializers.SerializerMethodField()
    is_trial_expired = serializers.SerializerMethodField()
    parent_tenant_name = serializers.CharField(source='parent_tenant.name', read_only=True)
    child_tenants_count = serializers.SerializerMethodField()
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    
    class Meta:
        model = Tenant
        fields = [
            'id', 'name', 'type', 'type_display', 'logo', 'subscription_plan', 'status',
            'parent_tenant', 'parent_tenant_name', 'email', 'phone', 'website',
            'address_line1', 'address_line2', 'city', 'state', 'postal_code', 'country',
            'max_users', 'max_data_volume', 'settings', 'features',
            'user_count', 'child_tenants_count', 'is_trial_expired',
            'created_at', 'updated_at', 'trial_ends_at'
        ]
        read_only_fields = [
            'id', 'parent_tenant_name', 'user_count', 'child_tenants_count',
            'is_trial_expired', 'created_at', 'updated_at'
        ]
    
    def get_user_count(self, obj):
        return obj.tenant_users.filter(is_active=True).count()
    
    def get_child_tenants_count(self, obj):
        return len(obj.get_all_child_tenants())
    
    def get_is_trial_expired(self, obj):
        return obj.is_trial_expired()


class TenantCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tenant
        fields = [
            'name', 'type', 'logo', 'subscription_plan', 'email', 'phone', 'website',
            'address_line1', 'address_line2', 'city', 'state', 'postal_code', 'country',
            'max_users', 'max_data_volume', 'settings', 'features'
        ]
    
    def create(self, validated_data):
        return super().create(validated_data)


class TenantUserSerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source='user.email', read_only=True)
    user_name = serializers.SerializerMethodField()
    invited_by_email = serializers.CharField(source='invited_by.email', read_only=True)
    
    class Meta:
        model = TenantUser
        fields = [
            'id', 'tenant', 'user', 'user_email', 'user_name', 'role', 'is_active',
            'joined_at', 'invited_by', 'invited_by_email'
        ]
        read_only_fields = [
            'id', 'tenant', 'user', 'user_email', 'user_name', 'joined_at',
            'invited_by', 'invited_by_email'
        ]
    
    def get_user_name(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}".strip() or obj.user.username


class TenantUserCreateSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(write_only=True)
    
    class Meta:
        model = TenantUser
        fields = ['email', 'role', 'is_active']
    
    def create(self, validated_data):
        email = validated_data.pop('email')
        tenant = self.context['tenant']
        
        # Get or create user
        from django.contrib.auth import get_user_model
        User = get_user_model()
        user, created = User.objects.get_or_create(
            email=email,
            defaults={'username': email, 'is_active': True}
        )
        
        # Create tenant user relationship
        tenant_user = TenantUser.objects.create(
            tenant=tenant,
            user=user,
            invited_by=self.context['request'].user,
            **validated_data
        )
        
        return tenant_user


class TenantInvitationSerializer(serializers.ModelSerializer):
    tenant_name = serializers.CharField(source='tenant.name', read_only=True)
    invited_by_name = serializers.SerializerMethodField()
    is_expired = serializers.SerializerMethodField()
    
    class Meta:
        model = TenantInvitation
        fields = [
            'id', 'tenant', 'tenant_name', 'email', 'role', 'invited_by', 'invited_by_name',
            'token', 'status', 'message', 'expires_at', 'is_expired', 'created_at', 'accepted_at'
        ]
        read_only_fields = [
            'id', 'tenant', 'tenant_name', 'invited_by', 'invited_by_name',
            'token', 'status', 'expires_at', 'is_expired', 'created_at', 'accepted_at'
        ]
    
    def get_invited_by_name(self, obj):
        return f"{obj.invited_by.first_name} {obj.invited_by.last_name}".strip() or obj.invited_by.username
    
    def get_is_expired(self, obj):
        return obj.is_expired()


class TenantInvitationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = TenantInvitation
        fields = ['email', 'role', 'message']
    
    def create(self, validated_data):
        tenant = self.context['tenant']
        invited_by = self.context['request'].user
        
        # Generate unique token
        import uuid
        token = str(uuid.uuid4())
        
        # Set expiration (7 days from now)
        from django.utils import timezone
        from datetime import timedelta
        expires_at = timezone.now() + timedelta(days=7)
        
        invitation = TenantInvitation.objects.create(
            tenant=tenant,
            invited_by=invited_by,
            token=token,
            expires_at=expires_at,
            **validated_data
        )
        
        return invitation


class TenantSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = TenantSettings
        fields = [
            'id', 'timezone', 'currency', 'date_format', 'language',
            'password_policy', 'session_timeout', 'two_factor_required',
            'email_notifications', 'sms_notifications', 'notification_preferences',
            'webhook_url', 'api_rate_limit', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class TenantStatsSerializer(serializers.Serializer):
    """Serializer for tenant statistics"""
    total_users = serializers.IntegerField()
    active_users = serializers.IntegerField()
    pending_invitations = serializers.IntegerField()
    data_volume_used = serializers.IntegerField()
    data_volume_percentage = serializers.FloatField()
    subscription_status = serializers.CharField()
    days_until_trial_expires = serializers.IntegerField(allow_null=True)


# Partner Serializers
class PartnerSerializer(serializers.ModelSerializer):
    """Serializer for Partner model"""
    tenant_name = serializers.CharField(source='tenant.name', read_only=True)
    tenant_type = serializers.CharField(source='tenant.type', read_only=True)
    approved_by_name = serializers.SerializerMethodField()
    total_earnings = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    commission_type_display = serializers.CharField(source='get_commission_type_display', read_only=True)
    
    class Meta:
        model = Partner
        fields = [
            'id', 'tenant', 'tenant_name', 'tenant_type', 'partner_code',
            'commission_type', 'commission_type_display', 'commission_percentage',
            'fixed_fee_amount', 'minimum_commission', 'maximum_commission',
            'status', 'status_display', 'is_approved', 'approved_by', 'approved_by_name',
            'approved_at', 'total_revenue_generated', 'total_commissions_earned',
            'total_subscriptions_created', 'total_earnings', 'settings', 'notes',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'tenant_name', 'tenant_type', 'approved_by_name', 'total_earnings',
            'status_display', 'commission_type_display', 'total_revenue_generated',
            'total_commissions_earned', 'total_subscriptions_created', 'created_at', 'updated_at'
        ]
    
    def get_approved_by_name(self, obj):
        if obj.approved_by:
            return f"{obj.approved_by.first_name} {obj.approved_by.last_name}".strip() or obj.approved_by.username
        return None
    
    def get_total_earnings(self, obj):
        return obj.get_total_earnings()


class PartnerCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating Partner instances"""
    class Meta:
        model = Partner
        fields = [
            'tenant', 'partner_code', 'commission_type', 'commission_percentage',
            'fixed_fee_amount', 'minimum_commission', 'maximum_commission',
            'status', 'settings', 'notes'
        ]
    
    def validate_partner_code(self, value):
        if Partner.objects.filter(partner_code=value).exists():
            raise serializers.ValidationError("Partner code already exists")
        return value
    
    def validate_commission_percentage(self, value):
        if value < 0 or value > 100:
            raise serializers.ValidationError("Commission percentage must be between 0 and 100")
        return value


class PartnerSubscriptionSerializer(serializers.ModelSerializer):
    """Serializer for PartnerSubscription model"""
    partner_name = serializers.CharField(source='partner.tenant.name', read_only=True)
    partner_code = serializers.CharField(source='partner.partner_code', read_only=True)
    tenant_name = serializers.CharField(source='tenant.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    commission_type_display = serializers.CharField(source='get_commission_type_display', read_only=True)
    
    class Meta:
        model = PartnerSubscription
        fields = [
            'id', 'partner', 'partner_name', 'partner_code', 'tenant', 'tenant_name',
            'subscription_plan', 'subscription_amount', 'billing_cycle',
            'commission_amount', 'commission_percentage', 'commission_type',
            'commission_type_display', 'status', 'status_display',
            'is_commission_paid', 'commission_paid_at', 'created_at', 'updated_at',
            'subscription_start_date', 'subscription_end_date'
        ]
        read_only_fields = [
            'id', 'partner_name', 'partner_code', 'tenant_name', 'status_display',
            'commission_type_display', 'commission_amount', 'commission_percentage',
            'commission_type', 'created_at', 'updated_at'
        ]


class PartnerSubscriptionCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating PartnerSubscription instances"""
    class Meta:
        model = PartnerSubscription
        fields = [
            'partner', 'tenant', 'subscription_plan', 'subscription_amount',
            'billing_cycle', 'subscription_start_date', 'subscription_end_date'
        ]
    
    def create(self, validated_data):
        partner = validated_data['partner']
        subscription_amount = validated_data['subscription_amount']
        
        # Calculate commission
        commission_amount = partner.calculate_commission(subscription_amount)
        
        # Create subscription with calculated commission
        subscription = PartnerSubscription.objects.create(
            commission_amount=commission_amount,
            commission_percentage=partner.commission_percentage,
            commission_type=partner.commission_type,
            **validated_data
        )
        
        # Create earning record
        PartnerEarning.objects.create(
            partner=partner,
            partner_subscription=subscription,
            commission_amount=commission_amount,
            base_amount=subscription_amount,
            commission_rate=partner.commission_percentage,
            description=f"Commission for {subscription.subscription_plan} subscription"
        )
        
        # Update partner statistics
        partner.total_subscriptions_created += 1
        partner.total_revenue_generated += subscription_amount
        partner.total_commissions_earned += commission_amount
        partner.save()
        
        return subscription


class PartnerEarningSerializer(serializers.ModelSerializer):
    """Serializer for PartnerEarning model"""
    partner_name = serializers.CharField(source='partner.tenant.name', read_only=True)
    partner_code = serializers.CharField(source='partner.partner_code', read_only=True)
    tenant_name = serializers.CharField(source='partner_subscription.tenant.name', read_only=True)
    subscription_plan = serializers.CharField(source='partner_subscription.subscription_plan', read_only=True)
    payment_status_display = serializers.CharField(source='get_payment_status_display', read_only=True)
    
    class Meta:
        model = PartnerEarning
        fields = [
            'id', 'partner', 'partner_name', 'partner_code', 'partner_subscription',
            'tenant_name', 'subscription_plan', 'commission_amount', 'base_amount',
            'commission_rate', 'payment_status', 'payment_status_display',
            'payment_reference', 'payment_date', 'payment_method', 'description',
            'notes', 'created_at', 'updated_at', 'earned_at'
        ]
        read_only_fields = [
            'id', 'partner_name', 'partner_code', 'tenant_name', 'subscription_plan',
            'payment_status_display', 'created_at', 'updated_at'
        ]


class PartnerCommissionReportSerializer(serializers.ModelSerializer):
    """Serializer for PartnerCommissionReport model"""
    partner_name = serializers.CharField(source='partner.tenant.name', read_only=True)
    partner_code = serializers.CharField(source='partner.partner_code', read_only=True)
    generated_by_name = serializers.SerializerMethodField()
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    period_display = serializers.SerializerMethodField()
    outstanding_amount = serializers.SerializerMethodField()
    
    class Meta:
        model = PartnerCommissionReport
        fields = [
            'id', 'partner', 'partner_name', 'partner_code', 'report_year', 'report_month',
            'period_display', 'total_subscriptions', 'total_revenue', 'total_commissions',
            'total_commissions_paid', 'total_commissions_pending', 'outstanding_amount',
            'status', 'status_display', 'generated_by', 'generated_by_name',
            'generated_at', 'sent_at', 'paid_at', 'report_data', 'pdf_file',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'partner_name', 'partner_code', 'period_display', 'outstanding_amount',
            'generated_by_name', 'status_display', 'total_commissions', 'total_commissions_paid',
            'total_commissions_pending', 'generated_at', 'sent_at', 'paid_at',
            'created_at', 'updated_at'
        ]
    
    def get_generated_by_name(self, obj):
        if obj.generated_by:
            return f"{obj.generated_by.first_name} {obj.generated_by.last_name}".strip() or obj.generated_by.username
        return None
    
    def get_period_display(self, obj):
        return obj.get_period_display()
    
    def get_outstanding_amount(self, obj):
        return obj.get_outstanding_amount()


class PartnerCommissionReportCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating PartnerCommissionReport instances"""
    class Meta:
        model = PartnerCommissionReport
        fields = ['partner', 'report_year', 'report_month']
    
    def validate(self, data):
        partner = data['partner']
        year = data['report_year']
        month = data['report_month']
        
        # Check if report already exists
        if PartnerCommissionReport.objects.filter(
            partner=partner, report_year=year, report_month=month
        ).exists():
            raise serializers.ValidationError(
                f"Commission report for {partner.tenant.name} already exists for {year}-{month:02d}"
            )
        
        return data


# Request/Response Serializers
class CommissionCalculationRequestSerializer(serializers.Serializer):
    """Serializer for commission calculation requests"""
    partner_id = serializers.UUIDField()
    subscription_amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    subscription_plan = serializers.CharField(max_length=20)


class CommissionCalculationResponseSerializer(serializers.Serializer):
    """Serializer for commission calculation responses"""
    commission_amount = serializers.DecimalField(max_digits=10, decimal_places=2)
    commission_type = serializers.CharField(max_length=20)
    commission_rate = serializers.DecimalField(max_digits=5, decimal_places=2)
    calculation_breakdown = serializers.DictField()


class PartnerDashboardStatsSerializer(serializers.Serializer):
    """Serializer for partner dashboard statistics"""
    partner_name = serializers.CharField()
    partner_code = serializers.CharField()
    status = serializers.CharField()
    
    # Monthly stats
    current_month_earnings = serializers.DecimalField(max_digits=10, decimal_places=2)
    current_month_subscriptions = serializers.IntegerField()
    current_month_revenue = serializers.DecimalField(max_digits=15, decimal_places=2)
    
    # Year-to-date stats
    ytd_earnings = serializers.DecimalField(max_digits=15, decimal_places=2)
    ytd_subscriptions = serializers.IntegerField()
    ytd_revenue = serializers.DecimalField(max_digits=15, decimal_places=2)
    
    # All-time stats
    total_earnings = serializers.DecimalField(max_digits=15, decimal_places=2)
    total_subscriptions = serializers.IntegerField()
    total_revenue = serializers.DecimalField(max_digits=15, decimal_places=2)
    
    # Pending amounts
    pending_commissions = serializers.DecimalField(max_digits=15, decimal_places=2)
    next_payment_date = serializers.DateField(allow_null=True)
    
    # Performance metrics
    average_commission_per_subscription = serializers.DecimalField(max_digits=10, decimal_places=2)
    commission_rate = serializers.DecimalField(max_digits=5, decimal_places=2)
