"""
Reconciliation admin configuration.

Provides Django admin interface for transaction and match result management.
"""

from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import Transaction, MatchResult, ReconciliationBatch, BankTransaction, Bill, Invoice, ReconciliationRun


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    """
    Admin interface for Transaction model.
    """
    
    list_display = [
        'reference_no', 'source', 'amount', 'currency', 'txn_date', 
        'status', 'ai_processed', 'confidence_display', 'created_at'
    ]
    list_filter = [
        'source', 'status', 'currency', 'ai_processed', 'txn_date', 'created_at'
    ]
    search_fields = [
        'reference_no', 'description', 'counterparty', 'external_id'
    ]
    readonly_fields = [
        'id', 'ai_processed', 'ai_confidence', 'ai_reasoning', 
        'created_at', 'updated_at', 'created_by', 'updated_by'
    ]
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'source', 'reference_no', 'amount', 'currency', 'txn_date')
        }),
        ('Details', {
            'fields': ('description', 'counterparty', 'account_number', 'external_id')
        }),
        ('Status', {
            'fields': ('status',)
        }),
        ('AI Processing', {
            'fields': ('ai_processed', 'ai_confidence', 'ai_reasoning'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('metadata',),
            'classes': ('collapse',)
        }),
        ('Audit', {
            'fields': ('created_at', 'updated_at', 'created_by', 'updated_by'),
            'classes': ('collapse',)
        })
    )
    
    def confidence_display(self, obj):
        """Display confidence score with color coding."""
        if obj.ai_confidence is None:
            return '-'
        
        if obj.ai_confidence >= 0.8:
            color = 'green'
        elif obj.ai_confidence >= 0.5:
            color = 'orange'
        else:
            color = 'red'
        
        return format_html(
            '<span style="color: {};">{:.2f}</span>',
            color,
            obj.ai_confidence
        )
    confidence_display.short_description = 'AI Confidence'
    
    def get_queryset(self, request):
        """Filter by tenant."""
        qs = super().get_queryset(request)
        if hasattr(request, 'tenant_id') and request.tenant_id:
            return qs.filter(tenant_id=request.tenant_id)
        return qs
    
    def save_model(self, request, obj, form, change):
        """Set tenant and user context."""
        if not change:  # Creating new object
            if hasattr(request, 'tenant_id'):
                obj.tenant_id = request.tenant_id
            obj.created_by = request.user
        else:
            obj.updated_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(MatchResult)
class MatchResultAdmin(admin.ModelAdmin):
    """
    Admin interface for MatchResult model.
    """
    
    list_display = [
        'transaction_link', 'matched_to', 'confidence_score', 'status',
        'match_type', 'reviewed_by', 'created_at'
    ]
    list_filter = [
        'status', 'match_type', 'confidence_score', 'created_at', 'reviewed_at'
    ]
    search_fields = [
        'matched_to', 'ai_reasoning', 'transaction__reference_no'
    ]
    readonly_fields = [
        'id', 'created_at', 'updated_at', 'created_by', 'updated_by'
    ]
    fieldsets = (
        ('Match Information', {
            'fields': ('id', 'transaction', 'matched_to', 'confidence_score', 'status')
        }),
        ('AI Details', {
            'fields': ('ai_reasoning', 'match_type', 'matching_criteria'),
            'classes': ('collapse',)
        }),
        ('Match Analysis', {
            'fields': ('amount_difference', 'date_difference'),
            'classes': ('collapse',)
        }),
        ('Review', {
            'fields': ('reviewed_by', 'reviewed_at', 'review_notes'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('metadata',),
            'classes': ('collapse',)
        }),
        ('Audit', {
            'fields': ('created_at', 'updated_at', 'created_by', 'updated_by'),
            'classes': ('collapse',)
        })
    )
    
    def transaction_link(self, obj):
        """Create link to transaction."""
        url = reverse('admin:reconciliation_transaction_change', args=[obj.transaction.id])
        return format_html('<a href="{}">{}</a>', url, obj.transaction.reference_no)
    transaction_link.short_description = 'Transaction'
    
    def get_queryset(self, request):
        """Filter by tenant."""
        qs = super().get_queryset(request)
        if hasattr(request, 'tenant_id') and request.tenant_id:
            return qs.filter(tenant_id=request.tenant_id)
        return qs
    
    def save_model(self, request, obj, form, change):
        """Set tenant and user context."""
        if not change:  # Creating new object
            if hasattr(request, 'tenant_id'):
                obj.tenant_id = request.tenant_id
            obj.created_by = request.user
        else:
            obj.updated_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(ReconciliationBatch)
class ReconciliationBatchAdmin(admin.ModelAdmin):
    """
    Admin interface for ReconciliationBatch model.
    """
    
    list_display = [
        'name', 'status', 'total_transactions', 'matched_transactions',
        'match_rate_display', 'processing_time', 'created_at'
    ]
    list_filter = [
        'status', 'created_at', 'started_at', 'completed_at'
    ]
    search_fields = [
        'name', 'description'
    ]
    readonly_fields = [
        'id', 'total_transactions', 'matched_transactions', 'unmatched_transactions',
        'ai_matches', 'manual_matches', 'started_at', 'completed_at',
        'processing_time', 'created_at', 'updated_at', 'created_by', 'updated_by'
    ]
    fieldsets = (
        ('Batch Information', {
            'fields': ('id', 'name', 'description', 'status')
        }),
        ('Statistics', {
            'fields': (
                'total_transactions', 'matched_transactions', 'unmatched_transactions',
                'ai_matches', 'manual_matches'
            )
        }),
        ('Processing', {
            'fields': ('started_at', 'completed_at', 'processing_time'),
            'classes': ('collapse',)
        }),
        ('Logs', {
            'fields': ('processing_log', 'error_log'),
            'classes': ('collapse',)
        }),
        ('Audit', {
            'fields': ('created_at', 'updated_at', 'created_by', 'updated_by'),
            'classes': ('collapse',)
        })
    )
    
    def match_rate_display(self, obj):
        """Display match rate percentage."""
        if obj.total_transactions > 0:
            rate = (obj.matched_transactions / obj.total_transactions) * 100
            return format_html('{:.1f}%', rate)
        return '-'
    match_rate_display.short_description = 'Match Rate'
    
    def get_queryset(self, request):
        """Filter by tenant."""
        qs = super().get_queryset(request)
        if hasattr(request, 'tenant_id') and request.tenant_id:
            return qs.filter(tenant_id=request.tenant_id)
        return qs
    
    def save_model(self, request, obj, form, change):
        """Set tenant and user context."""
        if not change:  # Creating new object
            if hasattr(request, 'tenant_id'):
                obj.tenant_id = request.tenant_id
            obj.created_by = request.user
        else:
            obj.updated_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(BankTransaction)
class BankTransactionAdmin(admin.ModelAdmin):
    """
    Admin interface for BankTransaction model.
    """
    
    list_display = [
        'reference_no', 'date', 'amount', 'currency', 'source', 'account_name', 'created_at'
    ]
    list_filter = [
        'source', 'currency', 'date', 'created_at'
    ]
    search_fields = [
        'reference_no', 'description', 'account_name'
    ]
    readonly_fields = [
        'id', 'created_at', 'updated_at', 'created_by', 'updated_by'
    ]
    fieldsets = (
        ('Transaction Information', {
            'fields': ('id', 'date', 'reference_no', 'amount', 'currency', 'source')
        }),
        ('Details', {
            'fields': ('description', 'account_name')
        }),
        ('Audit', {
            'fields': ('created_at', 'updated_at', 'created_by', 'updated_by'),
            'classes': ('collapse',)
        })
    )
    
    def get_queryset(self, request):
        """Filter by tenant."""
        qs = super().get_queryset(request)
        if hasattr(request, 'tenant_id') and request.tenant_id:
            return qs.filter(tenant_id=request.tenant_id)
        return qs
    
    def save_model(self, request, obj, form, change):
        """Set tenant and user context."""
        if not change:  # Creating new object
            if hasattr(request, 'tenant_id'):
                obj.tenant_id = request.tenant_id
            obj.created_by = request.user
        else:
            obj.updated_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(Bill)
class BillAdmin(admin.ModelAdmin):
    """
    Admin interface for Bill model.
    """
    
    list_display = [
        'bill_no', 'vendor', 'amount', 'due_date', 'status', 'created_at'
    ]
    list_filter = [
        'status', 'due_date', 'created_at'
    ]
    search_fields = [
        'bill_no', 'vendor', 'description'
    ]
    readonly_fields = [
        'id', 'created_at', 'updated_at', 'created_by', 'updated_by'
    ]
    fieldsets = (
        ('Bill Information', {
            'fields': ('id', 'bill_no', 'vendor', 'amount', 'due_date', 'status')
        }),
        ('Details', {
            'fields': ('description',)
        }),
        ('Audit', {
            'fields': ('created_at', 'updated_at', 'created_by', 'updated_by'),
            'classes': ('collapse',)
        })
    )
    
    def get_queryset(self, request):
        """Filter by tenant."""
        qs = super().get_queryset(request)
        if hasattr(request, 'tenant_id') and request.tenant_id:
            return qs.filter(tenant_id=request.tenant_id)
        return qs
    
    def save_model(self, request, obj, form, change):
        """Set tenant and user context."""
        if not change:  # Creating new object
            if hasattr(request, 'tenant_id'):
                obj.tenant_id = request.tenant_id
            obj.created_by = request.user
        else:
            obj.updated_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    """
    Admin interface for Invoice model.
    """
    
    list_display = [
        'invoice_no', 'customer', 'amount', 'issue_date', 'status', 'created_at'
    ]
    list_filter = [
        'status', 'issue_date', 'created_at'
    ]
    search_fields = [
        'invoice_no', 'customer', 'description'
    ]
    readonly_fields = [
        'id', 'created_at', 'updated_at', 'created_by', 'updated_by'
    ]
    fieldsets = (
        ('Invoice Information', {
            'fields': ('id', 'invoice_no', 'customer', 'amount', 'issue_date', 'status')
        }),
        ('Details', {
            'fields': ('description',)
        }),
        ('Audit', {
            'fields': ('created_at', 'updated_at', 'created_by', 'updated_by'),
            'classes': ('collapse',)
        })
    )
    
    def get_queryset(self, request):
        """Filter by tenant."""
        qs = super().get_queryset(request)
        if hasattr(request, 'tenant_id') and request.tenant_id:
            return qs.filter(tenant_id=request.tenant_id)
        return qs
    
    def save_model(self, request, obj, form, change):
        """Set tenant and user context."""
        if not change:  # Creating new object
            if hasattr(request, 'tenant_id'):
                obj.tenant_id = request.tenant_id
            obj.created_by = request.user
        else:
            obj.updated_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(ReconciliationRun)
class ReconciliationRunAdmin(admin.ModelAdmin):
    """
    Admin interface for ReconciliationRun model.
    """
    
    list_display = [
        'run_date', 'source', 'total_bank_transactions', 'total_invoices', 
        'total_bills', 'matches_found', 'match_rate_display', 'processing_time'
    ]
    list_filter = [
        'source', 'run_date', 'match_rate'
    ]
    search_fields = [
        'ai_engine_url'
    ]
    readonly_fields = [
        'id', 'run_date', 'total_bank_transactions', 'total_invoices', 
        'total_bills', 'matches_found', 'match_rate', 'processing_time',
        'created_at', 'updated_at', 'created_by', 'updated_by'
    ]
    fieldsets = (
        ('Run Information', {
            'fields': ('id', 'source', 'run_date', 'ai_engine_url')
        }),
        ('Statistics', {
            'fields': (
                'total_bank_transactions', 'total_invoices', 'total_bills',
                'matches_found', 'match_rate', 'processing_time'
            )
        }),
        ('Data', {
            'fields': ('payload', 'result'),
            'classes': ('collapse',)
        }),
        ('Audit', {
            'fields': ('created_at', 'updated_at', 'created_by', 'updated_by'),
            'classes': ('collapse',)
        })
    )
    
    def match_rate_display(self, obj):
        """Display match rate with color coding."""
        if obj.match_rate >= 80:
            color = 'green'
        elif obj.match_rate >= 60:
            color = 'orange'
        else:
            color = 'red'
        
        return format_html(
            '<span style="color: {};">{:.1f}%</span>',
            color,
            obj.match_rate
        )
    match_rate_display.short_description = 'Match Rate'
    
    def get_queryset(self, request):
        """Filter by tenant."""
        qs = super().get_queryset(request)
        if hasattr(request, 'tenant_id') and request.tenant_id:
            return qs.filter(tenant_id=request.tenant_id)
        return qs
    
    def save_model(self, request, obj, form, change):
        """Set tenant and user context."""
        if not change:  # Creating new object
            if hasattr(request, 'tenant_id'):
                obj.tenant_id = request.tenant_id
            obj.created_by = request.user
        else:
            obj.updated_by = request.user
        super().save_model(request, obj, form, change)


# Custom admin site configuration
admin.site.site_header = "Acurio Reconciliation Admin"
admin.site.site_title = "Acurio Admin"
admin.site.index_title = "Reconciliation Management"