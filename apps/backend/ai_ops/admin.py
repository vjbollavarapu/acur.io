from django.contrib import admin
from .models import AIModel, AIFeedback, AIModelPerformance


@admin.register(AIModel)
class AIModelAdmin(admin.ModelAdmin):
    list_display = ['name', 'version', 'status', 'model_type', 'accuracy', 'predictions_count', 'created_at']
    list_filter = ['status', 'model_type', 'created_at']
    search_fields = ['name', 'version', 'description']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'version', 'description', 'model_type')
        }),
        ('Status & Performance', {
            'fields': ('status', 'accuracy', 'predictions_count', 'last_trained')
        }),
        ('Configuration', {
            'fields': ('configuration',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(AIFeedback)
class AIFeedbackAdmin(admin.ModelAdmin):
    list_display = ['model', 'user', 'rating', 'category', 'is_resolved', 'created_at']
    list_filter = ['category', 'is_resolved', 'rating', 'created_at']
    search_fields = ['model__name', 'user__email', 'comment']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Feedback Information', {
            'fields': ('model', 'user', 'rating', 'comment', 'category')
        }),
        ('Context', {
            'fields': ('prediction_id', 'context')
        }),
        ('Resolution', {
            'fields': ('is_resolved', 'resolution_notes')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(AIModelPerformance)
class AIModelPerformanceAdmin(admin.ModelAdmin):
    list_display = ['model', 'metric_name', 'metric_value', 'metric_type', 'measured_at']
    list_filter = ['metric_type', 'measured_at']
    search_fields = ['model__name', 'metric_name']
    readonly_fields = ['measured_at']
    fieldsets = (
        ('Performance Information', {
            'fields': ('model', 'metric_name', 'metric_value', 'metric_type')
        }),
        ('Context', {
            'fields': ('context',)
        }),
        ('Timestamps', {
            'fields': ('measured_at',)
        })
    )