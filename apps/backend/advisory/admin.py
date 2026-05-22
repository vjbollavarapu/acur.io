"""
Advisory admin configuration.

Provides Django admin interface for advisory insights and reports management.
"""

from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import AdvisoryInsight, AdvisoryReport, AdvisoryTemplate, Feedback, AdvisoryRetrainLog


@admin.register(AdvisoryInsight)
class AdvisoryInsightAdmin(admin.ModelAdmin):
    """
    Admin interface for AdvisoryInsight model.
    """
    
    list_display = [
        'title', 'category', 'impact', 'confidence_display', 'created_at'
    ]
    list_filter = [
        'category', 'impact', 'confidence', 'created_at'
    ]
    search_fields = [
        'title', 'recommendation'
    ]
    readonly_fields = [
        'id', 'created_at', 'updated_at', 'created_by', 'updated_by'
    ]
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'title', 'category', 'impact', 'confidence')
        }),
        ('Content', {
            'fields': ('recommendation',)
        }),
        ('Metadata', {
            'fields': ('meta',),
            'classes': ('collapse',)
        }),
        ('Audit', {
            'fields': ('created_at', 'updated_at', 'created_by', 'updated_by'),
            'classes': ('collapse',)
        })
    )
    
    def confidence_display(self, obj):
        """Display confidence with color coding."""
        if obj.confidence >= 0.8:
            color = 'green'
        elif obj.confidence >= 0.6:
            color = 'orange'
        else:
            color = 'red'
        
        return format_html(
            '<span style="color: {};">{:.2f}</span>',
            color,
            obj.confidence
        )
    confidence_display.short_description = 'Confidence'
    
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


@admin.register(AdvisoryReport)
class AdvisoryReportAdmin(admin.ModelAdmin):
    """
    Admin interface for AdvisoryReport model.
    """
    
    list_display = [
        'title', 'report_type', 'status', 'period_display', 'total_insights',
        'total_estimated_impact_display', 'generated_at'
    ]
    list_filter = [
        'report_type', 'status', 'period_start', 'period_end', 'generated_at'
    ]
    search_fields = [
        'title', 'description', 'executive_summary'
    ]
    readonly_fields = [
        'id', 'total_insights', 'high_priority_insights', 'implemented_insights',
        'total_estimated_impact', 'generated_at', 'generation_time_ms',
        'ai_model_version', 'reviewed_by', 'reviewed_at', 'created_at', 'updated_at', 'created_by', 'updated_by'
    ]
    fieldsets = (
        ('Report Information', {
            'fields': ('id', 'title', 'description', 'report_type', 'status')
        }),
        ('Period', {
            'fields': ('period_start', 'period_end')
        }),
        ('Statistics', {
            'fields': ('total_insights', 'high_priority_insights', 'implemented_insights', 'total_estimated_impact')
        }),
        ('Content', {
            'fields': ('executive_summary', 'key_findings', 'recommendations'),
            'classes': ('collapse',)
        }),
        ('Generation', {
            'fields': ('generated_at', 'generation_time_ms', 'ai_model_version'),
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
    
    def period_display(self, obj):
        """Display report period."""
        return f"{obj.period_start} to {obj.period_end}"
    period_display.short_description = 'Period'
    
    def total_estimated_impact_display(self, obj):
        """Display total estimated impact."""
        if obj.total_estimated_impact:
            return f"${obj.total_estimated_impact:,.2f}"
        return '-'
    total_estimated_impact_display.short_description = 'Total Impact'
    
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


@admin.register(AdvisoryTemplate)
class AdvisoryTemplateAdmin(admin.ModelAdmin):
    """
    Admin interface for AdvisoryTemplate model.
    """
    
    list_display = [
        'name', 'template_type', 'is_active', 'usage_count', 'created_at'
    ]
    list_filter = [
        'template_type', 'is_active', 'created_at'
    ]
    search_fields = [
        'name', 'description'
    ]
    readonly_fields = [
        'id', 'usage_count', 'created_at', 'updated_at', 'created_by', 'updated_by'
    ]
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'name', 'description', 'template_type', 'is_active')
        }),
        ('Template Content', {
            'fields': ('title_template', 'recommendation_template', 'reasoning_template'),
            'classes': ('collapse',)
        }),
        ('Variables', {
            'fields': ('variables',),
            'classes': ('collapse',)
        }),
        ('Usage', {
            'fields': ('usage_count',),
            'classes': ('collapse',)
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


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    """
    Admin interface for Feedback model.
    """
    
    list_display = [
        'insight_title', 'acted_by_email', 'helpful', 'created_at', 'tenant_id'
    ]
    list_filter = ['helpful', 'created_at', 'tenant_id']
    search_fields = ['insight__title', 'acted_by__email', 'notes']
    readonly_fields = ['id', 'created_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Feedback Details', {
            'fields': ('insight', 'acted_by', 'helpful', 'notes')
        }),
        ('Audit Information', {
            'fields': ('id', 'created_at'),
            'classes': ('collapse',),
        }),
    )
    
    def insight_title(self, obj):
        return obj.insight.title[:50] + "..." if len(obj.insight.title) > 50 else obj.insight.title
    insight_title.short_description = 'Insight Title'
    
    def acted_by_email(self, obj):
        return obj.acted_by.email
    acted_by_email.short_description = 'User Email'
    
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


@admin.register(AdvisoryRetrainLog)
class AdvisoryRetrainLogAdmin(admin.ModelAdmin):
    """
    Admin interface for AdvisoryRetrainLog model.
    """
    
    list_display = [
        'retrain_type', 'status', 'feedback_count', 'helpful_ratio', 
        'started_at', 'completed_at', 'tenant_id'
    ]
    list_filter = ['retrain_type', 'status', 'started_at', 'tenant_id']
    search_fields = ['retrain_type', 'error_message']
    readonly_fields = ['id', 'started_at', 'completed_at']
    ordering = ['-started_at']
    
    fieldsets = (
        ('Retrain Details', {
            'fields': ('retrain_type', 'status', 'feedback_count', 'helpful_ratio', 'new_helpful_ratio')
        }),
        ('Parameters', {
            'fields': ('parameters_updated',),
            'classes': ('collapse',),
        }),
        ('Error Information', {
            'fields': ('error_message',),
            'classes': ('collapse',),
        }),
        ('Timestamps', {
            'fields': ('started_at', 'completed_at'),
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


# Custom admin site configuration
admin.site.site_header = "Acurio Advisory Admin"
admin.site.site_title = "Acurio Admin"
admin.site.index_title = "AI-Driven Advisory Management"