from django.contrib import admin
from .models import Revenue, Invoice, Receipt, FinancialMetric


@admin.register(Revenue)
class RevenueAdmin(admin.ModelAdmin):
    list_display = ['month', 'amount', 'currency', 'revenue_type', 'client_count', 'growth_rate', 'created_at']
    list_filter = ['revenue_type', 'currency', 'month', 'created_at']
    search_fields = ['month', 'notes']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Revenue Information', {
            'fields': ('month', 'amount', 'currency', 'revenue_type')
        }),
        ('Metrics', {
            'fields': ('client_count', 'average_deal_size', 'growth_rate')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'client_name', 'amount', 'currency', 'status', 'due_date', 'created_at']
    list_filter = ['status', 'currency', 'due_date', 'created_at']
    search_fields = ['invoice_number', 'client_name', 'client_email']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Invoice Information', {
            'fields': ('invoice_number', 'client_name', 'client_email', 'description')
        }),
        ('Financial Details', {
            'fields': ('amount', 'currency', 'tax_rate', 'tax_amount', 'total_amount')
        }),
        ('Status & Dates', {
            'fields': ('status', 'due_date', 'paid_date', 'payment_method')
        }),
        ('Line Items', {
            'fields': ('line_items',)
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(Receipt)
class ReceiptAdmin(admin.ModelAdmin):
    list_display = ['receipt_number', 'vendor_name', 'amount', 'currency', 'category', 'date', 'is_tax_deductible']
    list_filter = ['category', 'currency', 'is_business_expense', 'is_tax_deductible', 'date']
    search_fields = ['receipt_number', 'vendor_name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Receipt Information', {
            'fields': ('receipt_number', 'vendor_name', 'amount', 'currency', 'date')
        }),
        ('Classification', {
            'fields': ('category', 'is_business_expense', 'is_tax_deductible')
        }),
        ('Details', {
            'fields': ('description', 'attachment_url')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(FinancialMetric)
class FinancialMetricAdmin(admin.ModelAdmin):
    list_display = ['metric_name', 'metric_value', 'metric_type', 'currency', 'period_start', 'period_end']
    list_filter = ['metric_type', 'currency', 'period_start', 'period_end']
    search_fields = ['metric_name']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Metric Information', {
            'fields': ('metric_name', 'metric_value', 'metric_type', 'currency')
        }),
        ('Period', {
            'fields': ('period_start', 'period_end')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )