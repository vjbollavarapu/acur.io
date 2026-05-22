"""
Compliance admin configuration.

Provides Django admin interface for tax rules and filings management.
"""

from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import TaxRule, TaxFiling, TaxCategory, TrialBalance, FinancialReport, ComplianceResult, ForecastResult


@admin.register(TaxRule)
class TaxRuleAdmin(admin.ModelAdmin):
    """
    Admin interface for TaxRule model.
    """
    
    list_display = [
        'rule_name', 'country_code', 'jurisdiction', 'rate_display', 
        'effective_date', 'expiry_date', 'is_active', 'is_current_display'
    ]
    list_filter = [
        'country_code', 'jurisdiction', 'rule_type', 'is_active', 
        'effective_date', 'expiry_date'
    ]
    search_fields = [
        'rule_name', 'description', 'jurisdiction', 'country_code'
    ]
    readonly_fields = [
        'id', 'ai_category', 'ai_confidence', 'ai_reasoning', 
        'last_updated', 'created_at', 'updated_at', 'created_by', 'updated_by'
    ]
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'country_code', 'jurisdiction', 'rule_name', 'rule_type')
        }),
        ('Tax Details', {
            'fields': ('rate', 'effective_date', 'expiry_date', 'description')
        }),
        ('Thresholds', {
            'fields': ('minimum_threshold', 'maximum_threshold'),
            'classes': ('collapse',)
        }),
        ('AI Processing', {
            'fields': ('ai_category', 'ai_confidence', 'ai_reasoning'),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('is_active', 'last_updated')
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
    
    def rate_display(self, obj):
        """Display tax rate as percentage."""
        return f"{obj.get_rate_percentage():.2f}%"
    rate_display.short_description = 'Rate'
    
    def is_current_display(self, obj):
        """Display current status with color coding."""
        if obj.is_current():
            return format_html('<span style="color: green;">✓ Current</span>')
        else:
            return format_html('<span style="color: red;">✗ Not Current</span>')
    is_current_display.short_description = 'Current'
    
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


@admin.register(TaxFiling)
class TaxFilingAdmin(admin.ModelAdmin):
    """
    Admin interface for TaxFiling model.
    """
    
    list_display = [
        'jurisdiction', 'tax_year', 'period_display', 'liability_amount', 
        'filing_status', 'due_date', 'is_overdue_display', 'is_fully_paid_display'
    ]
    list_filter = [
        'filing_status', 'country_code', 'jurisdiction', 'tax_year', 
        'filing_type', 'due_date', 'submitted_at'
    ]
    search_fields = [
        'jurisdiction', 'filing_reference', 'country_code'
    ]
    readonly_fields = [
        'id', 'submitted_at', 'reviewed_by', 'reviewed_at', 'ai_processed',
        'ai_confidence', 'ai_reasoning', 'created_at', 'updated_at', 'created_by', 'updated_by'
    ]
    fieldsets = (
        ('Filing Information', {
            'fields': ('id', 'country_code', 'jurisdiction', 'tax_year', 'filing_type')
        }),
        ('Period', {
            'fields': ('period_start', 'period_end')
        }),
        ('Amounts', {
            'fields': ('liability_amount', 'payment_amount', 'payment_date', 'payment_method')
        }),
        ('Status', {
            'fields': ('filing_status', 'due_date', 'extension_date', 'submitted_at')
        }),
        ('Reference', {
            'fields': ('filing_reference',),
            'classes': ('collapse',)
        }),
        ('Review', {
            'fields': ('reviewed_by', 'reviewed_at', 'review_notes'),
            'classes': ('collapse',)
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
    
    def period_display(self, obj):
        """Display filing period."""
        return f"{obj.period_start} to {obj.period_end}"
    period_display.short_description = 'Period'
    
    def is_overdue_display(self, obj):
        """Display overdue status with color coding."""
        if obj.is_overdue():
            return format_html('<span style="color: red;">⚠ Overdue</span>')
        elif obj.is_due_soon():
            return format_html('<span style="color: orange;">⏰ Due Soon</span>')
        else:
            return format_html('<span style="color: green;">✓ On Time</span>')
    is_overdue_display.short_description = 'Status'
    
    def is_fully_paid_display(self, obj):
        """Display payment status."""
        if obj.is_fully_paid():
            return format_html('<span style="color: green;">✓ Paid</span>')
        else:
            balance = obj.get_balance_due()
            return format_html('<span style="color: red;">${:.2f} Due</span>', balance)
    is_fully_paid_display.short_description = 'Payment'
    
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


@admin.register(TaxCategory)
class TaxCategoryAdmin(admin.ModelAdmin):
    """
    Admin interface for TaxCategory model.
    """
    
    list_display = [
        'name', 'category_code', 'parent_category', 'is_deductible', 
        'tax_rate_display', 'is_active', 'subcategory_count'
    ]
    list_filter = [
        'is_active', 'is_deductible', 'parent_category'
    ]
    search_fields = [
        'name', 'description', 'category_code'
    ]
    readonly_fields = [
        'id', 'created_at', 'updated_at', 'created_by', 'updated_by'
    ]
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'name', 'description', 'category_code', 'parent_category')
        }),
        ('Categorization', {
            'fields': ('keywords', 'rules'),
            'classes': ('collapse',)
        }),
        ('Tax Implications', {
            'fields': ('is_deductible', 'tax_rate')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Audit', {
            'fields': ('created_at', 'updated_at', 'created_by', 'updated_by'),
            'classes': ('collapse',)
        })
    )
    
    def tax_rate_display(self, obj):
        """Display tax rate as percentage."""
        if obj.tax_rate:
            return f"{float(obj.tax_rate * 100):.2f}%"
        return '-'
    tax_rate_display.short_description = 'Tax Rate'
    
    def subcategory_count(self, obj):
        """Display number of subcategories."""
        count = obj.subcategories.count()
        if count > 0:
            return format_html('<span style="color: blue;">{}</span>', count)
        return '-'
    subcategory_count.short_description = 'Subcategories'
    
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


@admin.register(TrialBalance)
class TrialBalanceAdmin(admin.ModelAdmin):
    """
    Admin interface for TrialBalance model.
    """
    
    list_display = [
        'account_code', 'account_name', 'as_of', 'debit', 'credit', 
        'balance_display', 'balance_type_display'
    ]
    list_filter = [
        'as_of', 'account_code'
    ]
    search_fields = [
        'account_code', 'account_name'
    ]
    readonly_fields = [
        'id', 'created_at', 'updated_at', 'created_by', 'updated_by'
    ]
    fieldsets = (
        ('Account Information', {
            'fields': ('id', 'as_of', 'account_code', 'account_name')
        }),
        ('Balances', {
            'fields': ('debit', 'credit')
        }),
        ('Audit', {
            'fields': ('created_at', 'updated_at', 'created_by', 'updated_by'),
            'classes': ('collapse',)
        })
    )
    
    def balance_display(self, obj):
        """Display net balance."""
        balance = obj.get_balance()
        return f"${balance:,.2f}"
    balance_display.short_description = 'Net Balance'
    
    def balance_type_display(self, obj):
        """Display balance type with color coding."""
        if obj.is_debit_balance():
            return format_html('<span style="color: blue;">Debit</span>')
        elif obj.is_credit_balance():
            return format_html('<span style="color: red;">Credit</span>')
        else:
            return format_html('<span style="color: gray;">Zero</span>')
    balance_type_display.short_description = 'Type'
    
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


@admin.register(FinancialReport)
class FinancialReportAdmin(admin.ModelAdmin):
    """
    Admin interface for FinancialReport model.
    """
    
    list_display = [
        'report_type', 'as_of', 'title', 'currency', 'is_final', 
        'prepared_by', 'reviewed_by', 'balance_status'
    ]
    list_filter = [
        'report_type', 'is_final', 'currency', 'as_of', 'prepared_by', 'reviewed_by'
    ]
    search_fields = [
        'title', 'description', 'report_type'
    ]
    readonly_fields = [
        'id', 'reviewed_at', 'created_at', 'updated_at', 'created_by', 'updated_by'
    ]
    fieldsets = (
        ('Report Information', {
            'fields': ('id', 'report_type', 'as_of', 'title', 'description', 'currency')
        }),
        ('Data', {
            'fields': ('data',),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('is_final',)
        }),
        ('Preparation', {
            'fields': ('prepared_by',),
            'classes': ('collapse',)
        }),
        ('Review', {
            'fields': ('reviewed_by', 'reviewed_at'),
            'classes': ('collapse',)
        }),
        ('Audit', {
            'fields': ('created_at', 'updated_at', 'created_by', 'updated_by'),
            'classes': ('collapse',)
        })
    )
    
    def balance_status(self, obj):
        """Display balance status for balance sheets."""
        if obj.report_type == 'BalanceSheet':
            if obj.is_balanced():
                return format_html('<span style="color: green;">✓ Balanced</span>')
            else:
                return format_html('<span style="color: red;">✗ Unbalanced</span>')
        return '-'
    balance_status.short_description = 'Balance Status'
    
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


@admin.register(ComplianceResult)
class ComplianceResultAdmin(admin.ModelAdmin):
    """
    Admin interface for ComplianceResult model.
    """
    
    list_display = [
        'report_date', 'analysis_type', 'confidence_display', 'estimated_gst_display',
        'has_anomalies_display', 'is_reviewed', 'reviewed_by', 'created_at'
    ]
    list_filter = [
        'analysis_type', 'is_reviewed', 'confidence_score', 'report_date', 'reviewed_by'
    ]
    search_fields = [
        'remarks', 'analysis_type', 'ai_engine_version'
    ]
    readonly_fields = [
        'id', 'summary', 'confidence_score', 'ai_engine_version', 'processing_time',
        'reviewed_at', 'created_at', 'updated_at', 'created_by', 'updated_by'
    ]
    fieldsets = (
        ('Analysis Information', {
            'fields': ('id', 'report_date', 'analysis_type', 'ai_engine_version', 'processing_time')
        }),
        ('Results', {
            'fields': ('summary', 'confidence_score', 'remarks')
        }),
        ('Review Status', {
            'fields': ('is_reviewed', 'reviewed_by', 'reviewed_at', 'review_notes')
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
        if obj.is_high_confidence():
            color = 'green'
        elif obj.is_medium_confidence():
            color = 'orange'
        else:
            color = 'red'
        
        return format_html(
            '<span style="color: {};">{:.1%}</span>',
            color,
            obj.confidence_score
        )
    confidence_display.short_description = 'Confidence'
    
    def estimated_gst_display(self, obj):
        """Display estimated GST payable."""
        gst = obj.get_estimated_gst()
        return f"${gst:,.2f}"
    estimated_gst_display.short_description = 'Est. GST'
    
    def has_anomalies_display(self, obj):
        """Display anomaly status."""
        if obj.has_anomalies():
            anomalies = obj.get_anomalies()
            return format_html(
                '<span style="color: red;">⚠ {} anomalies</span>',
                len(anomalies)
            )
        else:
            return format_html('<span style="color: green;">✓ Clean</span>')
    has_anomalies_display.short_description = 'Anomalies'
    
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


@admin.register(ForecastResult)
class ForecastResultAdmin(admin.ModelAdmin):
    """
    Admin interface for ForecastResult model.
    """
    
    list_display = [
        'report_date', 'forecast_amount_display', 'confidence_display',
        'ma3_display', 'ma6_display', 'reasoning_short', 'created_at'
    ]
    list_filter = [
        'report_date', 'confidence_score', 'created_at'
    ]
    search_fields = [
        'reasoning', 'forecast_amount'
    ]
    readonly_fields = [
        'report_date', 'created_at', 'updated_at'
    ]
    fieldsets = (
        ('Forecast Details', {
            'fields': ('report_date', 'forecast_amount', 'confidence_score')
        }),
        ('Moving Averages', {
            'fields': ('ma3', 'ma6')
        }),
        ('Analysis', {
            'fields': ('reasoning',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def forecast_amount_display(self, obj):
        """Display forecast amount with formatting."""
        return f"${obj.forecast_amount:,.2f}"
    forecast_amount_display.short_description = 'Forecast Amount'
    
    def confidence_display(self, obj):
        """Display confidence score with color coding."""
        if obj.is_high_confidence():
            color = 'green'
        elif obj.is_medium_confidence():
            color = 'orange'
        else:
            color = 'red'
        
        return format_html(
            '<span style="color: {};">{:.1%}</span>',
            color,
            obj.confidence_score
        )
    confidence_display.short_description = 'Confidence'
    
    def ma3_display(self, obj):
        """Display 3-month moving average."""
        return f"${obj.ma3:,.2f}"
    ma3_display.short_description = 'MA3'
    
    def ma6_display(self, obj):
        """Display 6-month moving average."""
        return f"${obj.ma6:,.2f}"
    ma6_display.short_description = 'MA6'
    
    def reasoning_short(self, obj):
        """Display shortened reasoning."""
        if len(obj.reasoning) > 50:
            return obj.reasoning[:50] + "..."
        return obj.reasoning
    reasoning_short.short_description = 'Reasoning'
    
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
admin.site.site_header = "Acurio Compliance Admin"
admin.site.site_title = "Acurio Admin"
admin.site.index_title = "Tax Compliance Management"