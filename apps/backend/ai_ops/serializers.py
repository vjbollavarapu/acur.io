from rest_framework import serializers
from .models import AIModel, AIFeedback, AIModelPerformance


class AIModelSerializer(serializers.ModelSerializer):
    """Serializer for AI Model"""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    model_type_display = serializers.CharField(source='get_model_type_display', read_only=True)
    
    class Meta:
        model = AIModel
        fields = [
            'id', 'name', 'version', 'description', 'status', 'status_display',
            'accuracy', 'last_trained', 'predictions_count', 'model_type',
            'model_type_display', 'configuration', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class AIModelCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating AI Model"""
    
    class Meta:
        model = AIModel
        fields = [
            'name', 'version', 'description', 'status', 'accuracy',
            'last_trained', 'predictions_count', 'model_type', 'configuration'
        ]


class AIFeedbackSerializer(serializers.ModelSerializer):
    """Serializer for AI Feedback"""
    model_name = serializers.CharField(source='model.name', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    category_display = serializers.CharField(source='get_category_display', read_only=True)
    
    class Meta:
        model = AIFeedback
        fields = [
            'id', 'model', 'model_name', 'user', 'user_email', 'rating',
            'comment', 'category', 'category_display', 'prediction_id',
            'context', 'is_resolved', 'resolution_notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class AIFeedbackCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating AI Feedback"""
    
    class Meta:
        model = AIFeedback
        fields = [
            'model', 'rating', 'comment', 'category', 'prediction_id', 'context'
        ]


class AIModelPerformanceSerializer(serializers.ModelSerializer):
    """Serializer for AI Model Performance"""
    model_name = serializers.CharField(source='model.name', read_only=True)
    metric_type_display = serializers.CharField(source='get_metric_type_display', read_only=True)
    
    class Meta:
        model = AIModelPerformance
        fields = [
            'id', 'model', 'model_name', 'metric_name', 'metric_value',
            'metric_type', 'metric_type_display', 'measured_at', 'context'
        ]
        read_only_fields = ['id', 'measured_at']


class AIModelPerformanceCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating AI Model Performance"""
    
    class Meta:
        model = AIModelPerformance
        fields = [
            'model', 'metric_name', 'metric_value', 'metric_type', 'context'
        ]


class AIFeedbackStatsSerializer(serializers.Serializer):
    """Serializer for AI Feedback statistics"""
    total_feedback = serializers.IntegerField()
    positive_feedback = serializers.IntegerField()
    negative_feedback = serializers.IntegerField()
    neutral_feedback = serializers.IntegerField()
    average_rating = serializers.FloatField()
    feedback_by_model = serializers.DictField()


class AIModelStatsSerializer(serializers.Serializer):
    """Serializer for AI Model statistics"""
    total_models = serializers.IntegerField()
    active_models = serializers.IntegerField()
    training_models = serializers.IntegerField()
    inactive_models = serializers.IntegerField()
    average_accuracy = serializers.FloatField()
    total_predictions = serializers.IntegerField()
