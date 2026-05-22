from django.contrib import admin
from django.utils.html import format_html
from .models import OverdueInvoice, CreditAction


class CreditActionInline(admin.TabularInline):
    model = CreditAction
    extra = 0
    readonly_fields = ('executed_at',)
    fields = ('action_type', 'executed_at', 'notes')


@admin.register(OverdueInvoice)
class OverdueInvoiceAdmin(admin.ModelAdmin):
    list_display = (
        'invoice_no', 'customer', 'amount_display', 'due_date', 
        'days_overdue_display', 'status_display', 'created_at'
    )
    list_filter = ('status', 'due_date', 'created_at')
    search_fields = ('invoice_no', 'customer')
    readonly_fields = ('id', 'days_overdue', 'created_at', 'updated_at')
    inlines = [CreditActionInline]
    
    fieldsets = (
        ('Invoice Details', {
            'fields': ('id', 'invoice_no', 'customer', 'amount', 'due_date')
        }),
        ('Status', {
            'fields': ('status', 'days_overdue')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def amount_display(self, obj):
        return f"${obj.amount:,.2f}"
    amount_display.short_description = 'Amount'
    amount_display.admin_order_field = 'amount'

    def days_overdue_display(self, obj):
        if obj.days_overdue > 30:
            color = 'red'
        elif obj.days_overdue > 14:
            color = 'orange'
        else:
            color = 'green'
        return format_html(
            '<span style="color: {};">{} days</span>',
            color, obj.days_overdue
        )
    days_overdue_display.short_description = 'Days Overdue'
    days_overdue_display.admin_order_field = 'days_overdue'

    def status_display(self, obj):
        colors = {
            'pending': 'orange',
            'reminded': 'blue',
            'escalated': 'red',
            'resolved': 'green'
        }
        color = colors.get(obj.status, 'black')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color, obj.status.upper()
        )
    status_display.short_description = 'Status'
    status_display.admin_order_field = 'status'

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


@admin.register(CreditAction)
class CreditActionAdmin(admin.ModelAdmin):
    list_display = (
        'action_type', 'invoice_link', 'executed_at', 'notes_preview'
    )
    list_filter = ('action_type', 'executed_at')
    search_fields = ('invoice__invoice_no', 'invoice__customer', 'notes')
    readonly_fields = ('id', 'executed_at', 'created_at', 'updated_at')
    
    fieldsets = (
        ('Action Details', {
            'fields': ('id', 'action_type', 'invoice', 'executed_at')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def invoice_link(self, obj):
        return format_html(
            '<a href="{}">{}</a>',
            f'/admin/creditcontrol/overdueinvoice/{obj.invoice.id}/change/',
            f"{obj.invoice.invoice_no} - {obj.invoice.customer}"
        )
    invoice_link.short_description = 'Invoice'
    invoice_link.admin_order_field = 'invoice__invoice_no'

    def notes_preview(self, obj):
        if obj.notes:
            return obj.notes[:50] + '...' if len(obj.notes) > 50 else obj.notes
        return '-'
    notes_preview.short_description = 'Notes Preview'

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