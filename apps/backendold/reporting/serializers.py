from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    ReportTemplate, ScheduledReport, GeneratedReport, 
    ReportExport, AIReportMetrics, ReportSubscription, ReportDeliveryLog
)

User = get_user_model()

class ReportTemplateSerializer(serializers.ModelSerializer):
    """Serializer for report templates"""
    created_by_email = serializers.CharField(source='created_by.email', read_only=True)
    is_active_display = serializers.CharField(source='get_is_active_display', read_only=True)
    
    class Meta:
        model = ReportTemplate
        fields = [
            'id', 'name', 'description', 'report_type', 'template_config',
            'is_active', 'is_active_display', 'created_by_email',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by_email', 'created_at', 'updated_at']

class ReportTemplateCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating report templates"""
    
    class Meta:
        model = ReportTemplate
        fields = [
            'name', 'description', 'report_type', 'template_config', 'is_active'
        ]
    
    def create(self, validated_data):
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)

class ScheduledReportSerializer(serializers.ModelSerializer):
    """Serializer for scheduled reports"""
    template_name = serializers.CharField(source='template.name', read_only=True)
    created_by_email = serializers.CharField(source='created_by.email', read_only=True)
    frequency_display = serializers.CharField(source='get_frequency_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    next_run_display = serializers.SerializerMethodField()
    last_run_display = serializers.SerializerMethodField()
    recipients_count = serializers.SerializerMethodField()
    
    class Meta:
        model = ScheduledReport
        fields = [
            'id', 'name', 'description', 'template', 'template_name',
            'frequency', 'frequency_display', 'day_of_week', 'day_of_month',
            'time_of_day', 'next_run_at', 'next_run_display',
            'last_run_at', 'last_run_display', 'status', 'status_display',
            'recipients', 'recipients_count', 'report_config', 'is_active',
            'created_by_email', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'template_name', 'created_by_email', 'next_run_at', 'last_run_at', 'created_at', 'updated_at']
    
    def get_next_run_display(self, obj):
        return obj.next_run_at.strftime('%Y-%m-%d %H:%M') if obj.next_run_at else None
    
    def get_last_run_display(self, obj):
        return obj.last_run_at.strftime('%Y-%m-%d %H:%M') if obj.last_run_at else None
    
    def get_recipients_count(self, obj):
        return len(obj.recipients) if obj.recipients else 0

class ScheduledReportCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating scheduled reports"""
    
    class Meta:
        model = ScheduledReport
        fields = [
            'name', 'description', 'template', 'frequency', 'day_of_week',
            'day_of_month', 'time_of_day', 'recipients', 'report_config', 'is_active'
        ]
    
    def create(self, validated_data):
        validated_data['created_by'] = self.context['request'].user
        scheduled_report = super().create(validated_data)
        scheduled_report.next_run_at = scheduled_report.calculate_next_run()
        scheduled_report.save()
        return scheduled_report

class AIReportMetricsSerializer(serializers.ModelSerializer):
    """Serializer for AI report metrics"""
    
    class Meta:
        model = AIReportMetrics
        fields = [
            'id', 'tax_health_score', 'tax_health_factors', 'tax_health_recommendations',
            'reconciliation_completeness_percentage', 'total_transactions',
            'matched_transactions', 'unmatched_transactions', 'reconciliation_anomalies',
            'compliance_anomalies_count', 'compliance_anomalies', 'compliance_risk_score',
            'compliance_recommendations', 'overall_health_score', 'ai_insights',
            'risk_factors', 'improvement_suggestions', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

class GeneratedReportSerializer(serializers.ModelSerializer):
    """Serializer for generated reports"""
    template_name = serializers.CharField(source='template.name', read_only=True)
    generated_by_email = serializers.CharField(source='generated_by.email', read_only=True)
    scheduled_report_name = serializers.CharField(source='scheduled_report.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    duration_display = serializers.SerializerMethodField()
    file_size_display = serializers.SerializerMethodField()
    ai_metrics = AIReportMetricsSerializer(read_only=True)
    exports_count = serializers.SerializerMethodField()
    
    class Meta:
        model = GeneratedReport
        fields = [
            'id', 'title', 'description', 'template', 'template_name',
            'scheduled_report', 'scheduled_report_name', 'report_type',
            'status', 'status_display', 'generated_by_email', 'generated_at',
            'completed_at', 'duration_display', 'report_data', 'report_metadata',
            'file_path', 'file_size', 'file_size_display', 'error_message',
            'is_archived', 'archived_at', 'ai_metrics', 'exports_count'
        ]
        read_only_fields = ['id', 'template_name', 'scheduled_report_name', 'generated_by_email', 
                           'generated_at', 'completed_at', 'duration_display', 'file_size_display', 'exports_count']
    
    def get_duration_display(self, obj):
        duration = obj.duration
        if duration:
            total_seconds = int(duration.total_seconds())
            minutes, seconds = divmod(total_seconds, 60)
            return f"{minutes}m {seconds}s"
        return None
    
    def get_file_size_display(self, obj):
        if obj.file_size:
            size = obj.file_size
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size < 1024.0:
                    return f"{size:.1f} {unit}"
                size /= 1024.0
        return None
    
    def get_exports_count(self, obj):
        return obj.exports.count()

class GeneratedReportCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating generated reports"""
    
    class Meta:
        model = GeneratedReport
        fields = [
            'title', 'description', 'template', 'scheduled_report',
            'report_type', 'report_data', 'report_metadata'
        ]
    
    def create(self, validated_data):
        validated_data['generated_by'] = self.context['request'].user
        return super().create(validated_data)

class ReportExportSerializer(serializers.ModelSerializer):
    """Serializer for report exports"""
    generated_report_title = serializers.CharField(source='generated_report.title', read_only=True)
    exported_by_email = serializers.CharField(source='exported_by.email', read_only=True)
    export_format_display = serializers.CharField(source='get_export_format_display', read_only=True)
    file_size_display = serializers.SerializerMethodField()
    
    class Meta:
        model = ReportExport
        fields = [
            'id', 'generated_report', 'generated_report_title',
            'export_format', 'export_format_display', 'file_path',
            'file_size', 'file_size_display', 'exported_by_email',
            'exported_at', 'download_count', 'last_downloaded_at'
        ]
        read_only_fields = ['id', 'generated_report_title', 'exported_by_email', 
                           'exported_at', 'download_count', 'last_downloaded_at']
    
    def get_file_size_display(self, obj):
        if obj.file_size:
            size = obj.file_size
            for unit in ['B', 'KB', 'MB', 'GB']:
                if size < 1024.0:
                    return f"{size:.1f} {unit}"
                size /= 1024.0
        return None

class ReportSubscriptionSerializer(serializers.ModelSerializer):
    """Serializer for report subscriptions"""
    scheduled_report_name = serializers.CharField(source='scheduled_report.name', read_only=True)
    scheduled_report_frequency = serializers.CharField(source='scheduled_report.frequency', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    
    class Meta:
        model = ReportSubscription
        fields = [
            'id', 'user', 'user_email', 'scheduled_report', 'scheduled_report_name',
            'scheduled_report_frequency', 'is_active', 'subscribed_at', 'unsubscribed_at'
        ]
        read_only_fields = ['id', 'user_email', 'scheduled_report_name', 
                           'scheduled_report_frequency', 'subscribed_at', 'unsubscribed_at']

class ReportDeliveryLogSerializer(serializers.ModelSerializer):
    """Serializer for report delivery logs"""
    generated_report_title = serializers.CharField(source='generated_report.title', read_only=True)
    delivery_method_display = serializers.CharField(source='get_delivery_method_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = ReportDeliveryLog
        fields = [
            'id', 'generated_report', 'generated_report_title',
            'recipient_email', 'delivery_method', 'delivery_method_display',
            'status', 'status_display', 'sent_at', 'error_message', 'retry_count'
        ]
        read_only_fields = ['id', 'generated_report_title', 'sent_at']

# Request/Response Serializers
class ReportGenerationRequestSerializer(serializers.Serializer):
    """Serializer for report generation requests"""
    report_type = serializers.ChoiceField(choices=[
        ('tax_health', 'Tax Health Score'),
        ('reconciliation_completeness', 'Reconciliation Completeness'),
        ('compliance_anomalies', 'Compliance Anomalies'),
        ('comprehensive', 'Comprehensive Report'),
    ])
    period_start = serializers.DateTimeField()
    period_end = serializers.DateTimeField()
    template_id = serializers.IntegerField(required=False, allow_null=True)
    report_config = serializers.JSONField(required=False, default=dict)

class ReportExportRequestSerializer(serializers.Serializer):
    """Serializer for report export requests"""
    report_id = serializers.IntegerField()
    export_format = serializers.ChoiceField(choices=[
        ('pdf', 'PDF'),
        ('excel', 'Excel'),
        ('json', 'JSON'),
        ('csv', 'CSV'),
    ])

class ScheduledReportUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating scheduled reports"""
    
    class Meta:
        model = ScheduledReport
        fields = [
            'name', 'description', 'frequency', 'day_of_week',
            'day_of_month', 'time_of_day', 'recipients', 'report_config', 'is_active'
        ]
    
    def update(self, instance, validated_data):
        updated_instance = super().update(instance, validated_data)
        # Recalculate next run time if schedule changed
        if any(field in validated_data for field in ['frequency', 'day_of_week', 'day_of_month', 'time_of_day']):
            updated_instance.next_run_at = updated_instance.calculate_next_run()
            updated_instance.save()
        return updated_instance

class ReportDashboardStatsSerializer(serializers.Serializer):
    """Serializer for report dashboard statistics"""
    total_reports = serializers.IntegerField()
    scheduled_reports = serializers.IntegerField()
    completed_reports = serializers.IntegerField()
    failed_reports = serializers.IntegerField()
    pending_reports = serializers.IntegerField()
    total_exports = serializers.IntegerField()
    avg_generation_time = serializers.DurationField()
    last_report_date = serializers.DateTimeField(allow_null=True)
    next_scheduled_report = serializers.DateTimeField(allow_null=True)

class AIInsightsSerializer(serializers.Serializer):
    """Serializer for AI insights"""
    overall_health_score = serializers.FloatField()
    tax_health_score = serializers.FloatField()
    reconciliation_completeness = serializers.FloatField()
    compliance_risk_score = serializers.FloatField()
    total_anomalies = serializers.IntegerField()
    total_recommendations = serializers.IntegerField()
    ai_insights = serializers.ListField(child=serializers.CharField())
    risk_factors = serializers.ListField()
    improvement_suggestions = serializers.ListField()