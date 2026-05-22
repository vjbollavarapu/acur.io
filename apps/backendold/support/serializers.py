"""
Serializers for Support System
"""

from rest_framework import serializers
from .models import (
    SupportTicket, TicketComment, KnowledgeBaseArticle, SupportFAQ,
    ServiceLevelAgreement, SupportSurvey, SupportAutomation
)


class SupportTicketSerializer(serializers.ModelSerializer):
    """Serializer for Support Tickets"""
    
    class Meta:
        model = SupportTicket
        fields = [
            'id', 'subject', 'description', 'priority', 'status', 'category',
            'assigned_to', 'created_by', 'tenant', 'created_at', 'updated_at',
            'resolved_at', 'closed_at'
        ]
        read_only_fields = [
            'id', 'created_by', 'tenant', 'created_at', 'updated_at',
            'resolved_at', 'closed_at'
        ]


class TicketCommentSerializer(serializers.ModelSerializer):
    """Serializer for Ticket Comments"""
    
    class Meta:
        model = TicketComment
        fields = [
            'id', 'ticket', 'content', 'author', 'is_internal',
            'created_at', 'updated_at', 'tenant'
        ]
        read_only_fields = [
            'id', 'author', 'tenant', 'created_at', 'updated_at'
        ]


class KnowledgeBaseArticleSerializer(serializers.ModelSerializer):
    """Serializer for Knowledge Base Articles"""
    
    class Meta:
        model = KnowledgeBaseArticle
        fields = [
            'id', 'title', 'content', 'category', 'tags', 'author',
            'status', 'view_count', 'helpful_count', 'created_at',
            'updated_at', 'tenant'
        ]
        read_only_fields = [
            'id', 'author', 'view_count', 'helpful_count', 'created_at',
            'updated_at', 'tenant'
        ]


class SupportFAQSerializer(serializers.ModelSerializer):
    """Serializer for Support FAQs"""
    
    class Meta:
        model = SupportFAQ
        fields = [
            'id', 'question', 'answer', 'category', 'tags', 'is_published',
            'view_count', 'helpful_count', 'created_at', 'updated_at', 'tenant'
        ]
        read_only_fields = [
            'id', 'view_count', 'helpful_count', 'created_at',
            'updated_at', 'tenant'
        ]


class ServiceLevelAgreementSerializer(serializers.ModelSerializer):
    """Serializer for Service Level Agreements"""
    
    class Meta:
        model = ServiceLevelAgreement
        fields = [
            'id', 'name', 'description', 'response_time_hours',
            'resolution_time_hours', 'is_active', 'created_at',
            'updated_at', 'tenant'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'tenant']


class SupportSurveySerializer(serializers.ModelSerializer):
    """Serializer for Support Surveys"""
    
    class Meta:
        model = SupportSurvey
        fields = [
            'id', 'title', 'description', 'questions', 'is_active',
            'created_at', 'updated_at', 'tenant'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'tenant']


class SupportAutomationSerializer(serializers.ModelSerializer):
    """Serializer for Support Automations"""
    
    class Meta:
        model = SupportAutomation
        fields = [
            'id', 'name', 'description', 'trigger_conditions',
            'actions', 'is_active', 'created_at', 'updated_at', 'tenant'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'tenant']
