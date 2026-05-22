"""
Reconciliation Serializers

Serializers for reconciliation models and API responses.
"""

from rest_framework import serializers
from .models import (
    TransactionImport, Transaction, ReconciliationJob, 
    ReconciliationResult, ReconciliationRule, AIModel,
    AIMatch, AIExplanation, ReconciliationReport, ReconciliationVersion, MatchRule
)


class TransactionImportSerializer(serializers.ModelSerializer):
    """Serializer for transaction imports"""
    user_email = serializers.CharField(source='user.email', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    source_system_display = serializers.CharField(source='get_source_system_display', read_only=True)
    file_type_display = serializers.CharField(source='get_file_type_display', read_only=True)
    processing_time = serializers.SerializerMethodField()
    
    class Meta:
        model = TransactionImport
        fields = [
            'id', 'file_name', 'file_type', 'file_type_display', 'source_system', 
            'source_system_display', 'status', 'status_display', 'total_records',
            'valid_records', 'invalid_records', 'user_email', 'mapping_config',
            'created_at', 'updated_at', 'processed_at', 'processing_time'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'processed_at']
    
    def get_processing_time(self, obj):
        """Calculate processing time"""
        if obj.processed_at and obj.created_at:
            delta = obj.processed_at - obj.created_at
            return str(delta)
        return None


class TransactionSerializer(serializers.ModelSerializer):
    """Serializer for transactions"""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    transaction_type_display = serializers.CharField(source='get_transaction_type_display', read_only=True)
    matched_transaction_id = serializers.CharField(source='matched_transaction.id', read_only=True)
    import_file_name = serializers.CharField(source='import_record.file_name', read_only=True)
    
    class Meta:
        model = Transaction
        fields = [
            'id', 'transaction_id', 'transaction_date', 'amount', 'currency',
            'transaction_type', 'transaction_type_display', 'description', 'reference',
            'category', 'account_number', 'account_name', 'status', 'status_display',
            'matched_transaction_id', 'match_confidence', 'source_system',
            'is_flagged', 'flag_reason', 'notes', 'import_file_name',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ReconciliationJobSerializer(serializers.ModelSerializer):
    """Serializer for reconciliation jobs"""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    priority_display = serializers.CharField(source='get_priority_display', read_only=True)
    created_by_email = serializers.CharField(source='created_by.email', read_only=True)
    match_rate = serializers.SerializerMethodField()
    processing_time = serializers.SerializerMethodField()
    
    class Meta:
        model = ReconciliationJob
        fields = [
            'id', 'name', 'description', 'status', 'status_display', 'priority',
            'priority_display', 'config', 'ai_model', 'confidence_threshold',
            'source_data', 'target_data', 'total_records', 'matched_records',
            'unmatched_records', 'match_rate', 'confidence_scores',
            'created_by_email', 'created_at', 'updated_at', 'started_at',
            'completed_at', 'processing_time'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'started_at', 'completed_at']
    
    def get_match_rate(self, obj):
        """Calculate match rate percentage"""
        if obj.total_records > 0:
            return round((obj.matched_records / obj.total_records) * 100, 2)
        return 0
    
    def get_processing_time(self, obj):
        """Calculate processing time"""
        if obj.completed_at and obj.started_at:
            delta = obj.completed_at - obj.started_at
            return str(delta)
        return None


class ReconciliationResultSerializer(serializers.ModelSerializer):
    """Serializer for reconciliation results"""
    match_type_display = serializers.CharField(source='get_match_type_display', read_only=True)
    verified_by_email = serializers.CharField(source='verified_by.email', read_only=True)
    
    class Meta:
        model = ReconciliationResult
        fields = [
            'id', 'source_record_id', 'target_record_id', 'match_type',
            'match_type_display', 'confidence_score', 'source_data', 'target_data',
            'ai_analysis', 'suggested_matches', 'is_verified', 'verified_by_email',
            'verified_at', 'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'verified_at']


class ReconciliationRuleSerializer(serializers.ModelSerializer):
    """Serializer for reconciliation rules"""
    rule_type_display = serializers.CharField(source='get_rule_type_display', read_only=True)
    created_by_email = serializers.CharField(source='created_by.email', read_only=True)
    
    class Meta:
        model = ReconciliationRule
        fields = [
            'id', 'name', 'description', 'rule_type', 'rule_type_display',
            'is_active', 'source_field', 'target_field', 'match_criteria',
            'weight', 'conditions', 'created_by_email', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class AIModelSerializer(serializers.ModelSerializer):
    """Serializer for AI models"""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    created_by_email = serializers.CharField(source='created_by.email', read_only=True)
    
    class Meta:
        model = AIModel
        fields = [
            'id', 'name', 'version', 'description', 'status', 'status_display',
            'model_type', 'parameters', 'training_data', 'accuracy', 'precision',
            'recall', 'f1_score', 'created_by_email', 'created_at', 'updated_at',
            'last_trained_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'last_trained_at']


class ImportFileSerializer(serializers.Serializer):
    """Serializer for file upload validation"""
    file = serializers.FileField()
    file_type = serializers.ChoiceField(choices=['csv', 'excel', 'json'])
    source_system = serializers.ChoiceField(choices=['bank', 'erp', 'manual'])
    mapping_config = serializers.JSONField(required=False, default=dict)


class ReconciliationConfigSerializer(serializers.Serializer):
    """Serializer for reconciliation configuration"""
    ai_model = serializers.CharField(default='default')
    confidence_threshold = serializers.FloatField(default=0.8, min_value=0.0, max_value=1.0)
    match_rules = serializers.ListField(
        child=serializers.DictField(),
        default=list
    )
    auto_approve_threshold = serializers.FloatField(default=0.95, min_value=0.0, max_value=1.0)
    enable_fuzzy_matching = serializers.BooleanField(default=True)
    fuzzy_threshold = serializers.FloatField(default=0.7, min_value=0.0, max_value=1.0)


class AIMatchSerializer(serializers.ModelSerializer):
    """Serializer for AI matches"""
    match_type_display = serializers.CharField(source='get_match_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    reviewed_by_name = serializers.CharField(source='reviewed_by.get_full_name', read_only=True)
    source_transaction_data = serializers.SerializerMethodField()
    target_transaction_data = serializers.SerializerMethodField()
    
    class Meta:
        model = AIMatch
        fields = [
            'id', 'source_transaction', 'target_transaction', 'match_type', 'match_type_display',
            'confidence_score', 'status', 'status_display', 'ai_model', 'matching_factors',
            'similarity_scores', 'amount_tolerance', 'date_tolerance', 'reviewed_by_name',
            'reviewed_at', 'review_notes', 'created_at', 'updated_at',
            'source_transaction_data', 'target_transaction_data'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'reviewed_at']
    
    def get_source_transaction_data(self, obj):
        """Get source transaction details"""
        if obj.source_transaction:
            return {
                'id': str(obj.source_transaction.id),
                'transaction_id': obj.source_transaction.transaction_id,
                'amount': float(obj.source_transaction.amount),
                'date': obj.source_transaction.transaction_date.isoformat(),
                'description': obj.source_transaction.description,
                'account_number': obj.source_transaction.account_number
            }
        return None
    
    def get_target_transaction_data(self, obj):
        """Get target transaction details"""
        if obj.target_transaction:
            return {
                'id': str(obj.target_transaction.id),
                'transaction_id': obj.target_transaction.transaction_id,
                'amount': float(obj.target_transaction.amount),
                'date': obj.target_transaction.transaction_date.isoformat(),
                'description': obj.target_transaction.description,
                'account_number': obj.target_transaction.account_number
            }
        return None


class AIExplanationSerializer(serializers.ModelSerializer):
    """Serializer for AI explanations"""
    explanation_type_display = serializers.CharField(source='get_explanation_type_display', read_only=True)
    severity_display = serializers.CharField(source='get_severity_display', read_only=True)
    resolved_by_name = serializers.CharField(source='resolved_by.get_full_name', read_only=True)
    transaction_data = serializers.SerializerMethodField()
    
    class Meta:
        model = AIExplanation
        fields = [
            'id', 'transaction', 'transaction_data', 'explanation_type', 'explanation_type_display',
            'title', 'description', 'severity', 'severity_display', 'ai_model', 'analysis_data',
            'suggested_actions', 'is_resolved', 'resolved_by_name', 'resolved_at',
            'resolution_notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'resolved_at']
    
    def get_transaction_data(self, obj):
        """Get transaction details"""
        if obj.transaction:
            return {
                'id': str(obj.transaction.id),
                'transaction_id': obj.transaction.transaction_id,
                'amount': float(obj.transaction.amount),
                'date': obj.transaction.transaction_date.isoformat(),
                'description': obj.transaction.description,
                'account_number': obj.transaction.account_number
            }
        return None


class ReconciliationReportSerializer(serializers.ModelSerializer):
    """Serializer for reconciliation reports"""
    report_type_display = serializers.CharField(source='get_report_type_display', read_only=True)
    report_format_display = serializers.CharField(source='get_report_format_display', read_only=True)
    generated_by_name = serializers.CharField(source='generated_by.get_full_name', read_only=True)
    file_size_display = serializers.SerializerMethodField()
    
    class Meta:
        model = ReconciliationReport
        fields = [
            'id', 'name', 'report_type', 'report_type_display', 'version',
            'reconciliation_job', 'summary', 'matched_transactions', 'unmatched_transactions',
            'anomalies', 'report_file_path', 'report_file_size', 'file_size_display',
            'report_format', 'report_format_display', 'generated_by_name',
            'generated_at'
        ]
        read_only_fields = ['id', 'generated_at']
    
    def get_file_size_display(self, obj):
        """Format file size for display"""
        if obj.report_file_size:
            size = obj.report_file_size
            if size < 1024:
                return f"{size} B"
            elif size < 1024 * 1024:
                return f"{size / 1024:.1f} KB"
            else:
                return f"{size / (1024 * 1024):.1f} MB"
        return None


class ReconciliationVersionSerializer(serializers.ModelSerializer):
    """Serializer for reconciliation versions"""
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    
    class Meta:
        model = ReconciliationVersion
        fields = [
            'id', 'version_number', 'description', 'change_summary',
            'reconciliation_job', 'reconciliation_report', 'snapshot_data',
            'created_by_name', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class MatchRuleSerializer(serializers.ModelSerializer):
    """Serializer for match rules"""
    rule_type_display = serializers.CharField(source='get_rule_type_display', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    
    class Meta:
        model = MatchRule
        fields = [
            'id', 'name', 'description', 'rule_type', 'rule_type_display',
            'is_active', 'priority', 'config', 'weight', 'conditions',
            'usage_count', 'success_rate', 'last_used', 'created_by_name',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'usage_count', 'success_rate', 'last_used', 'created_at', 'updated_at']


class ReconciliationReportRequestSerializer(serializers.Serializer):
    """Serializer for reconciliation report requests"""
    job_id = serializers.UUIDField()
    report_type = serializers.ChoiceField(choices=['standard', 'detailed', 'summary', 'anomaly'], default='standard')
    include_ai_analysis = serializers.BooleanField(default=True)
    format = serializers.ChoiceField(choices=['json', 'csv', 'excel', 'pdf'], default='json')


class AIMatchRequestSerializer(serializers.Serializer):
    """Serializer for AI match requests"""
    source_transaction_ids = serializers.ListField(
        child=serializers.UUIDField(),
        allow_empty=False
    )
    target_transaction_ids = serializers.ListField(
        child=serializers.UUIDField(),
        allow_empty=False
    )
    confidence_threshold = serializers.FloatField(default=0.8, min_value=0.0, max_value=1.0)
    match_types = serializers.ListField(
        child=serializers.ChoiceField(choices=['exact', 'tolerance', 'fuzzy', 'ml_suggested']),
        required=False
    )


class ManualMatchRequestSerializer(serializers.Serializer):
    """Serializer for manual match requests"""
    source_transaction_id = serializers.UUIDField()
    target_transaction_id = serializers.UUIDField()
    notes = serializers.CharField(required=False, allow_blank=True)


class BatchActionRequestSerializer(serializers.Serializer):
    """Serializer for batch action requests"""
    match_ids = serializers.ListField(
        child=serializers.UUIDField(),
        allow_empty=False
    )
    notes = serializers.CharField(required=False, allow_blank=True)
    reason = serializers.CharField(required=False, allow_blank=True)