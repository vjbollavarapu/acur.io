"""
Decision Log serializers for API endpoints.

Provides DRF serializers for decision log operations.
"""

from rest_framework import serializers
from .models import DecisionLog


class DecisionLogSerializer(serializers.ModelSerializer):
    """Serializer for DecisionLog model."""
    acted_by_name = serializers.CharField(source='acted_by.get_full_name', read_only=True)
    acted_by_email = serializers.CharField(source='acted_by.email', read_only=True)

    class Meta:
        model = DecisionLog
        fields = [
            'id', 'insight_id', 'category', 'action_taken', 'result',
            'acted_by', 'acted_by_name', 'acted_by_email', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class DecisionLogCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating DecisionLog entries."""
    
    class Meta:
        model = DecisionLog
        fields = [
            'insight_id', 'category', 'action_taken', 'result'
        ]

    def create(self, validated_data):
        """Create a new decision log entry."""
        # The tenant_id and acted_by will be set by the view
        return DecisionLog.objects.create(**validated_data)
