"""
Serializers for Help System
"""

from rest_framework import serializers
from .models import HelpArticle, HelpTooltip, DemoData, Language, Translation, UserPreference


class HelpArticleSerializer(serializers.ModelSerializer):
    """Serializer for Help Articles"""
    
    class Meta:
        model = HelpArticle
        fields = [
            'id', 'title', 'slug', 'content', 'summary', 'category',
            'meta_description', 'keywords', 'view_count', 'helpful_count',
            'not_helpful_count', 'author', 'status', 'created_at', 'updated_at',
            'published_at', 'tenant'
        ]
        read_only_fields = [
            'id', 'view_count', 'helpful_count', 'not_helpful_count',
            'created_at', 'updated_at', 'tenant'
        ]


class HelpTooltipSerializer(serializers.ModelSerializer):
    """Serializer for Help Tooltips"""
    
    class Meta:
        model = HelpTooltip
        fields = [
            'id', 'element_id', 'title', 'content', 'position',
            'trigger_type', 'is_active', 'created_at', 'updated_at', 'tenant'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'tenant']


class DemoDataSerializer(serializers.ModelSerializer):
    """Serializer for Demo Data"""
    
    class Meta:
        model = DemoData
        fields = [
            'id', 'name', 'description', 'data_type', 'data_json',
            'is_active', 'created_at', 'updated_at', 'tenant'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'tenant']


class LanguageSerializer(serializers.ModelSerializer):
    """Serializer for Languages"""
    
    class Meta:
        model = Language
        fields = [
            'id', 'code', 'name', 'native_name', 'is_default',
            'date_format', 'time_format', 'currency_code', 'currency_symbol',
            'is_active', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class TranslationSerializer(serializers.ModelSerializer):
    """Serializer for Translations"""
    
    class Meta:
        model = Translation
        fields = [
            'id', 'key', 'language', 'text', 'context',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class UserPreferenceSerializer(serializers.ModelSerializer):
    """Serializer for User Preferences"""
    
    class Meta:
        model = UserPreference
        fields = [
            'id', 'user', 'language', 'theme', 'show_tooltips',
            'show_demo_mode', 'help_level', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']
