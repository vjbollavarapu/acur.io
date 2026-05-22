"""
Core serializers for the prjdjango project.

Provides serializers for base models and system configuration.
"""

from rest_framework import serializers
from core.models import SystemConfiguration, TenantContext


class SystemConfigurationSerializer(serializers.ModelSerializer):
    """
    Serializer for system configuration.
    """
    
    class Meta:
        model = SystemConfiguration
        fields = [
            'id', 'key', 'value', 'description', 'is_active',
            'created_at', 'updated_at', 'created_by', 'updated_by'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by', 'updated_by']
    
    def validate_key(self, value):
        """Validate that key is unique."""
        if self.instance and self.instance.key == value:
            return value
        
        if SystemConfiguration.objects.filter(key=value).exists():
            raise serializers.ValidationError("Configuration key already exists.")
        
        return value


class TenantContextSerializer(serializers.ModelSerializer):
    """
    Serializer for tenant context.
    """
    
    class Meta:
        model = TenantContext
        fields = [
            'user', 'current_tenant_id', 'last_tenant_switch'
        ]
        read_only_fields = ['user']
    
    def validate_current_tenant_id(self, value):
        """Validate that user has access to the tenant."""
        if value and hasattr(self, 'context') and 'request' in self.context:
            user = self.context['request'].user
            # Add tenant access validation here
            # This would check if user has membership in the tenant
        return value


# AI Engine Request/Response Serializers
class ReconciliationRequestSerializer(serializers.Serializer):
    """Serializer for AI reconciliation requests."""
    bank_transactions = serializers.ListField(
        child=serializers.DictField(),
        help_text="List of bank transactions to reconcile"
    )
    invoices = serializers.ListField(
        child=serializers.DictField(),
        help_text="List of invoices to match against"
    )
    receipts = serializers.ListField(
        child=serializers.DictField(),
        help_text="List of receipts to match against"
    )
    matching_rules = serializers.ListField(
        child=serializers.DictField(),
        required=False,
        help_text="Custom matching rules"
    )


class TaxClassificationRequestSerializer(serializers.Serializer):
    """Serializer for AI tax classification requests."""
    transaction_description = serializers.CharField(
        max_length=500,
        help_text="Description of the transaction to classify"
    )
    amount = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        help_text="Transaction amount"
    )
    context = serializers.DictField(
        required=False,
        help_text="Additional context for classification"
    )


class ForecastRequestSerializer(serializers.Serializer):
    """Serializer for AI forecasting requests."""
    transactions = serializers.ListField(
        child=serializers.DictField(),
        help_text="Historical transaction data"
    )
    tax_filings = serializers.ListField(
        child=serializers.DictField(),
        help_text="Historical tax filing data"
    )
    forecast_period = serializers.IntegerField(
        default=30,
        help_text="Forecast period in days"
    )


class AnomalyDetectionRequestSerializer(serializers.Serializer):
    """Serializer for AI anomaly detection requests."""
    transactions = serializers.ListField(
        child=serializers.DictField(),
        help_text="Transaction data to analyze"
    )
    detection_sensitivity = serializers.FloatField(
        default=0.1,
        min_value=0.0,
        max_value=1.0,
        help_text="Anomaly detection sensitivity"
    )


class AIResponseSerializer(serializers.Serializer):
    """Serializer for AI engine responses."""
    task_id = serializers.CharField(
        help_text="Unique task identifier"
    )
    status = serializers.CharField(
        help_text="Task status (PENDING, RUNNING, COMPLETED, FAILED)"
    )
    message = serializers.CharField(
        help_text="Status message"
    )
    result = serializers.DictField(
        required=False,
        help_text="AI analysis results"
    )
    confidence_score = serializers.FloatField(
        required=False,
        help_text="Confidence score of the analysis"
    )
    reasoning = serializers.CharField(
        required=False,
        help_text="AI reasoning for the analysis"
    )
