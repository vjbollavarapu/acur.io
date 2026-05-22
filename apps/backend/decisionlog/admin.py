"""
Decision Log admin configuration.

Provides Django admin interface for managing decision logs.
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import DecisionLog


@admin.register(DecisionLog)
class DecisionLogAdmin(admin.ModelAdmin):
    list_display = (
        'category', 'action_taken', 'acted_by', 'created_at', 'insight_id'
    )
    list_filter = ('category', 'created_at', 'acted_by')
    search_fields = ('action_taken', 'result', 'insight_id')
    readonly_fields = ('id', 'created_at')
    ordering = ['-created_at']

    fieldsets = (
        ('Decision Details', {
            'fields': ('insight_id', 'category', 'action_taken', 'result', 'acted_by')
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