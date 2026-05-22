"""
Advisory serializers for API endpoints.

Provides serializers for AdvisoryInsight, AdvisoryReport, and AdvisoryTemplate models.
"""

from rest_framework import serializers
from decimal import Decimal
from datetime import datetime, timedelta
from .models import AdvisoryInsight, AdvisoryReport, AdvisoryTemplate, Feedback, AdvisoryRetrainLog


class AdvisoryInsightSerializer(serializers.ModelSerializer):
    """
    Serializer for AdvisoryInsight model.
    """
    
    # Computed fields
    is_high_impact = serializers.SerializerMethodField()
    confidence_level = serializers.SerializerMethodField()
    
    class Meta:
        model = AdvisoryInsight
        fields = [
            'id', 'category', 'title', 'recommendation', 'confidence', 'impact',
            'meta', 'created_at', 'is_high_impact', 'confidence_level'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_is_high_impact(self, obj):
        """Get whether this insight has high impact."""
        return obj.is_high_impact()
    
    def get_confidence_level(self, obj):
        """Get confidence level as string."""
        return obj.get_confidence_level()
    
    def validate_confidence(self, value):
        """Validate confidence score."""
        if not 0.0 <= value <= 1.0:
            raise serializers.ValidationError("Confidence must be between 0.0 and 1.0")
        return value


class AdvisoryReportSerializer(serializers.ModelSerializer):
    """
    Serializer for AdvisoryReport model.
    """
    
    # Computed fields
    is_completed = serializers.BooleanField(read_only=True)
    is_published = serializers.BooleanField(read_only=True)
    reviewed_by_name = serializers.SerializerMethodField()
    insight_count = serializers.SerializerMethodField()
    
    class Meta:
        model = AdvisoryReport
        fields = [
            'id', 'title', 'description', 'report_type', 'status',
            'period_start', 'period_end', 'total_insights', 'high_priority_insights',
            'implemented_insights', 'total_estimated_impact', 'executive_summary',
            'key_findings', 'recommendations', 'generated_at', 'generation_time_ms',
            'ai_model_version', 'reviewed_by', 'reviewed_by_name', 'reviewed_at',
            'review_notes', 'is_completed', 'is_published', 'insight_count',
            'metadata', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'total_insights', 'high_priority_insights', 'implemented_insights',
            'total_estimated_impact', 'generated_at', 'generation_time_ms',
            'ai_model_version', 'reviewed_by', 'reviewed_at', 'created_at', 'updated_at'
        ]
    
    def get_reviewed_by_name(self, obj):
        """Get the name of the user who reviewed this report."""
        if obj.reviewed_by:
            return f"{obj.reviewed_by.first_name} {obj.reviewed_by.last_name}".strip() or obj.reviewed_by.username
        return None
    
    def get_insight_count(self, obj):
        """Get number of insights in this report."""
        return obj.get_insights().count()
    
    def validate_period_start(self, value):
        """Validate period start date."""
        if value > datetime.now().date():
            raise serializers.ValidationError("Period start date cannot be in the future")
        return value
    
    def validate_period_end(self, value):
        """Validate period end date."""
        if value > datetime.now().date():
            raise serializers.ValidationError("Period end date cannot be in the future")
        return value
    
    def validate(self, attrs):
        """Validate report data."""
        # Validate period dates
        period_start = attrs.get('period_start')
        period_end = attrs.get('period_end')
        
        if period_start and period_end and period_start >= period_end:
            raise serializers.ValidationError("Period start date must be before period end date")
        
        return attrs


class AdvisoryTemplateSerializer(serializers.ModelSerializer):
    """
    Serializer for AdvisoryTemplate model.
    """
    
    # Computed fields
    is_available = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = AdvisoryTemplate
        fields = [
            'id', 'name', 'description', 'template_type', 'title_template',
            'recommendation_template', 'reasoning_template', 'variables',
            'is_active', 'usage_count', 'is_available', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'usage_count', 'created_at', 'updated_at'
        ]
    
    def validate_name(self, value):
        """Validate template name."""
        if not value or len(value) < 3:
            raise serializers.ValidationError("Template name must be at least 3 characters")
        return value
    
    def validate_variables(self, value):
        """Validate template variables."""
        if not isinstance(value, dict):
            raise serializers.ValidationError("Variables must be a dictionary")
        return value


class AdvisoryInsightCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating advisory insights.
    """
    
    class Meta:
        model = AdvisoryInsight
        fields = [
            'category', 'title', 'recommendation', 'confidence', 'impact', 'meta'
        ]
    
    def validate_category(self, value):
        """Validate category."""
        valid_categories = [choice[0] for choice in AdvisoryInsight.CATEGORY_CHOICES]
        if value not in valid_categories:
            raise serializers.ValidationError(f"Category must be one of: {valid_categories}")
        return value
    
    def validate_confidence(self, value):
        """Validate confidence score."""
        if not 0.0 <= value <= 1.0:
            raise serializers.ValidationError("Confidence must be between 0.0 and 1.0")
        return value


class AdvisoryInsightFilterSerializer(serializers.Serializer):
    """
    Serializer for filtering advisory insights.
    """
    
    category = serializers.ChoiceField(
        choices=AdvisoryInsight.CATEGORY_CHOICES,
        required=False
    )
    impact = serializers.ChoiceField(
        choices=AdvisoryInsight.IMPACT_CHOICES,
        required=False
    )
    date_from = serializers.DateTimeField(required=False)
    date_to = serializers.DateTimeField(required=False)
    min_confidence = serializers.FloatField(
        min_value=0.0,
        max_value=1.0,
        required=False
    )
    max_confidence = serializers.FloatField(
        min_value=0.0,
        max_value=1.0,
        required=False
    )
    
    def validate(self, attrs):
        """Validate filter data."""
        date_from = attrs.get('date_from')
        date_to = attrs.get('date_to')
        
        if date_from and date_to and date_from > date_to:
            raise serializers.ValidationError("date_from must be before date_to")
        
        min_confidence = attrs.get('min_confidence')
        max_confidence = attrs.get('max_confidence')
        
        if min_confidence is not None and max_confidence is not None and min_confidence > max_confidence:
            raise serializers.ValidationError("min_confidence must be less than or equal to max_confidence")
        
        return attrs


class FeedbackSerializer(serializers.ModelSerializer):
    """
    Serializer for Feedback model.
    """
    acted_by_name = serializers.CharField(source='acted_by.get_full_name', read_only=True)
    acted_by_email = serializers.CharField(source='acted_by.email', read_only=True)
    insight_title = serializers.CharField(source='insight.title', read_only=True)
    
    class Meta:
        model = Feedback
        fields = [
            'id', 'insight', 'insight_title', 'helpful', 'notes', 
            'acted_by', 'acted_by_name', 'acted_by_email', 'created_at'
        ]
        read_only_fields = ['id', 'acted_by', 'acted_by_name', 'acted_by_email', 'created_at']


class FeedbackCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating feedback.
    """
    class Meta:
        model = Feedback
        fields = ['insight', 'helpful', 'notes']
    
    def validate_insight(self, value):
        """Ensure the insight belongs to the current tenant."""
        if hasattr(self.context.get('request'), 'tenant_id'):
            if value.tenant_id != self.context['request'].tenant_id:
                raise serializers.ValidationError("Insight does not belong to current tenant.")
        return value


class AdvisoryRetrainLogSerializer(serializers.ModelSerializer):
    """
    Serializer for AdvisoryRetrainLog model.
    """
    class Meta:
        model = AdvisoryRetrainLog
        fields = [
            'id', 'retrain_type', 'status', 'feedback_count', 
            'helpful_ratio', 'new_helpful_ratio', 'parameters_updated',
            'error_message', 'started_at', 'completed_at'
        ]
        read_only_fields = ['id', 'started_at', 'completed_at']
