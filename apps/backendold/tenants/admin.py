from django.contrib import admin
from .models import Tenant, TenantUser, TenantInvitation, TenantSettings


@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = ('name', 'type', 'subscription_plan', 'status', 'parent_tenant', 'created_at')
    list_filter = ('type', 'subscription_plan', 'status', 'created_at')
    search_fields = ('name', 'email', 'type')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'type', 'logo', 'subscription_plan', 'status')
        }),
        ('Hierarchy', {
            'fields': ('parent_tenant',)
        }),
        ('Contact Information', {
            'fields': ('email', 'phone', 'website')
        }),
        ('Address', {
            'fields': ('address_line1', 'address_line2', 'city', 'state', 'postal_code', 'country'),
            'classes': ('collapse',)
        }),
        ('Subscription Details', {
            'fields': ('max_users', 'max_data_volume', 'trial_ends_at'),
            'classes': ('collapse',)
        }),
        ('Settings', {
            'fields': ('settings', 'features'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at')
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('parent_tenant')


@admin.register(TenantUser)
class TenantUserAdmin(admin.ModelAdmin):
    list_display = ('user', 'tenant', 'role', 'is_active', 'joined_at')
    list_filter = ('role', 'is_active', 'joined_at', 'tenant__type')
    search_fields = ('user__email', 'user__username', 'tenant__name')
    ordering = ('-joined_at',)
    
    fieldsets = (
        ('User & Tenant', {
            'fields': ('user', 'tenant', 'role', 'is_active')
        }),
        ('Invitation Details', {
            'fields': ('invited_by', 'joined_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('joined_at',)


@admin.register(TenantInvitation)
class TenantInvitationAdmin(admin.ModelAdmin):
    list_display = ('email', 'tenant', 'role', 'status', 'invited_by', 'created_at', 'expires_at')
    list_filter = ('status', 'role', 'created_at', 'tenant__type')
    search_fields = ('email', 'tenant__name', 'invited_by__email')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Invitation Details', {
            'fields': ('tenant', 'email', 'role', 'status', 'message')
        }),
        ('Token & Expiry', {
            'fields': ('token', 'expires_at'),
            'classes': ('collapse',)
        }),
        ('Invitation Info', {
            'fields': ('invited_by', 'created_at', 'accepted_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('token', 'created_at', 'accepted_at')


@admin.register(TenantSettings)
class TenantSettingsAdmin(admin.ModelAdmin):
    list_display = ('tenant', 'timezone', 'currency', 'two_factor_required', 'created_at')
    list_filter = ('timezone', 'currency', 'two_factor_required', 'email_notifications', 'sms_notifications')
    search_fields = ('tenant__name',)
    ordering = ('-created_at',)
    
    fieldsets = (
        ('General Settings', {
            'fields': ('tenant', 'timezone', 'currency', 'date_format', 'language')
        }),
        ('Security Settings', {
            'fields': ('password_policy', 'session_timeout', 'two_factor_required'),
            'classes': ('collapse',)
        }),
        ('Notification Settings', {
            'fields': ('email_notifications', 'sms_notifications', 'notification_preferences'),
            'classes': ('collapse',)
        }),
        ('Integration Settings', {
            'fields': ('webhook_url', 'api_rate_limit'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at')