from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from admin_management.models import (
    SubscriptionPlan, TenantSubscription, UsageAnalytics, SystemLog,
    BillingTransaction, SystemMetrics, FeatureFlag, AdminAuditLog
)

@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ['name', 'plan_type', 'monthly_price', 'yearly_price', 'max_clients', 'is_active', 'is_featured']
    list_filter = ['plan_type', 'is_active', 'is_featured']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at', 'yearly_discount_percentage']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'plan_type', 'description', 'is_active', 'is_featured')
        }),
        ('Pricing', {
            'fields': ('monthly_price', 'yearly_price', 'setup_fee', 'yearly_discount_percentage')
        }),
        ('Stripe Integration', {
            'fields': ('stripe_price_id_monthly', 'stripe_price_id_yearly', 'stripe_product_id'),
            'classes': ('collapse',)
        }),
        ('Limits', {
            'fields': ('max_clients', 'max_users_per_client', 'max_ai_runs_per_month', 
                      'max_reports_per_month', 'max_transactions_per_month')
        }),
        ('Features', {
            'fields': ('features',),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(TenantSubscription)
class TenantSubscriptionAdmin(admin.ModelAdmin):
    list_display = ['tenant_name', 'plan_name', 'status', 'billing_cycle', 'amount', 'days_remaining', 'created_at']
    list_filter = ['status', 'billing_cycle', 'plan__plan_type']
    search_fields = ['tenant__name', 'plan__name']
    readonly_fields = ['created_at', 'updated_at', 'days_remaining', 'is_trial_active']
    
    def tenant_name(self, obj):
        return obj.tenant.name
    tenant_name.short_description = 'Tenant'
    
    def plan_name(self, obj):
        return obj.plan.name
    plan_name.short_description = 'Plan'
    
    fieldsets = (
        ('Subscription Details', {
            'fields': ('tenant', 'plan', 'status', 'billing_cycle', 'amount', 'currency')
        }),
        ('Stripe Integration', {
            'fields': ('stripe_customer_id', 'stripe_subscription_id', 'stripe_payment_method_id'),
            'classes': ('collapse',)
        }),
        ('Period Information', {
            'fields': ('current_period_start', 'current_period_end', 'cancel_at_period_end', 'canceled_at')
        }),
        ('Trial Information', {
            'fields': ('trial_start', 'trial_end', 'is_trial_active'),
            'classes': ('collapse',)
        }),
        ('Usage Tracking', {
            'fields': ('current_period_transactions', 'current_period_ai_runs', 'current_period_reports'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at', 'days_remaining'),
            'classes': ('collapse',)
        }),
    )

@admin.register(UsageAnalytics)
class UsageAnalyticsAdmin(admin.ModelAdmin):
    list_display = ['tenant_name', 'resource_type', 'count', 'recorded_at']
    list_filter = ['resource_type', 'recorded_at']
    search_fields = ['tenant__name']
    readonly_fields = ['recorded_at']
    date_hierarchy = 'recorded_at'
    
    def tenant_name(self, obj):
        return obj.tenant.name
    tenant_name.short_description = 'Tenant'

@admin.register(SystemLog)
class SystemLogAdmin(admin.ModelAdmin):
    list_display = ['timestamp', 'level', 'category', 'tenant_name', 'message_preview']
    list_filter = ['level', 'category', 'timestamp']
    search_fields = ['message', 'tenant__name', 'user__email']
    readonly_fields = ['timestamp']
    date_hierarchy = 'timestamp'
    
    def tenant_name(self, obj):
        return obj.tenant.name if obj.tenant else 'System'
    tenant_name.short_description = 'Tenant'
    
    def message_preview(self, obj):
        return obj.message[:50] + '...' if len(obj.message) > 50 else obj.message
    message_preview.short_description = 'Message'

@admin.register(BillingTransaction)
class BillingTransactionAdmin(admin.ModelAdmin):
    list_display = ['tenant_name', 'transaction_type', 'status', 'total_amount', 'currency', 'created_at']
    list_filter = ['transaction_type', 'status', 'currency', 'created_at']
    search_fields = ['tenant_subscription__tenant__name', 'description']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'
    
    def tenant_name(self, obj):
        return obj.tenant_subscription.tenant.name
    tenant_name.short_description = 'Tenant'

@admin.register(SystemMetrics)
class SystemMetricsAdmin(admin.ModelAdmin):
    list_display = ['metric_type', 'value', 'unit', 'recorded_at']
    list_filter = ['metric_type', 'recorded_at']
    readonly_fields = ['recorded_at']
    date_hierarchy = 'recorded_at'

@admin.register(FeatureFlag)
class FeatureFlagAdmin(admin.ModelAdmin):
    list_display = ['tenant_name', 'feature_type', 'is_enabled', 'created_at']
    list_filter = ['feature_type', 'is_enabled']
    search_fields = ['tenant__name']
    readonly_fields = ['created_at', 'updated_at']
    
    def tenant_name(self, obj):
        return obj.tenant.name
    tenant_name.short_description = 'Tenant'

@admin.register(AdminAuditLog)
class AdminAuditLogAdmin(admin.ModelAdmin):
    list_display = ['admin_email', 'action_type', 'resource_type', 'created_at']
    list_filter = ['action_type', 'created_at']
    search_fields = ['admin_user__email', 'resource_type', 'description']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'
    
    def admin_email(self, obj):
        return obj.admin_user.email
    admin_email.short_description = 'Admin User'
