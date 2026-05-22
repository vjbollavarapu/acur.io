from django.contrib import admin
from django.utils.html import format_html
from .models import Notification

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'level', 'recipient', 'is_read', 'created_at', 'tenant_id'
    )
    list_filter = ('level', 'is_read', 'created_at', 'tenant_id')
    search_fields = ('title', 'body', 'recipient__email', 'recipient__first_name', 'recipient__last_name')
    readonly_fields = ('id', 'created_at')
    ordering = ['-created_at']
    
    fieldsets = (
        ('Notification Details', {
            'fields': ('title', 'body', 'level', 'recipient', 'is_read')
        }),
        ('Metadata', {
            'fields': ('metadata',),
            'classes': ('collapse',),
        }),
        ('Audit Information', {
            'fields': ('id', 'created_at'),
            'classes': ('collapse',),
        }),
    )
    
    def get_queryset(self, request):
        """Filter by tenant for multi-tenancy"""
        qs = super().get_queryset(request)
        if hasattr(request, 'tenant') and request.tenant:
            return qs.filter(tenant=request.tenant)
        return qs
    
    def save_model(self, request, obj, form, change):
        """Set tenant on save"""
        if not change and hasattr(request, 'tenant') and request.tenant:
            obj.tenant = request.tenant
        super().save_model(request, obj, form, change)
    
    def level_colored(self, obj):
        colors = {
            'INFO': 'blue',
            'WARN': 'orange', 
            'ALERT': 'red'
        }
        color = colors.get(obj.level, 'gray')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.level
        )
    level_colored.short_description = 'Level'