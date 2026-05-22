"""
Secure ViewSets for Help System with Tenant Isolation
"""

from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.core.exceptions import PermissionDenied
from tenants.middleware import TenantContextMixin
from .models import HelpArticle, HelpTooltip, DemoData, Language, Translation, UserPreference
from .serializers import (
    HelpArticleSerializer, HelpTooltipSerializer, DemoDataSerializer,
    LanguageSerializer, TranslationSerializer, UserPreferenceSerializer
)


class HelpArticleViewSet(TenantContextMixin, viewsets.ModelViewSet):
    """
    ViewSet for Help Articles with automatic tenant filtering
    """
    serializer_class = HelpArticleSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Automatically filtered by tenant context"""
        return HelpArticle.objects.filter(status='published')
    
    @action(detail=True, methods=['post'])
    def mark_helpful(self, request, pk=None):
        """Mark article as helpful"""
        article = self.get_object()
        article.helpful_count += 1
        article.save(update_fields=['helpful_count'])
        return Response({'status': 'marked as helpful'})
    
    @action(detail=True, methods=['post'])
    def mark_not_helpful(self, request, pk=None):
        """Mark article as not helpful"""
        article = self.get_object()
        article.not_helpful_count += 1
        article.save(update_fields=['not_helpful_count'])
        return Response({'status': 'marked as not helpful'})


class HelpTooltipViewSet(TenantContextMixin, viewsets.ModelViewSet):
    """
    ViewSet for Help Tooltips with automatic tenant filtering
    """
    serializer_class = HelpTooltipSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Automatically filtered by tenant context"""
        return HelpTooltip.objects.filter(is_active=True)


class DemoDataViewSet(TenantContextMixin, viewsets.ModelViewSet):
    """
    ViewSet for Demo Data with automatic tenant filtering
    """
    serializer_class = DemoDataSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Automatically filtered by tenant context"""
        return DemoData.objects.filter(is_active=True)


class LanguageViewSet(TenantContextMixin, viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for Languages with automatic tenant filtering
    """
    serializer_class = LanguageSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Automatically filtered by tenant context"""
        return Language.objects.filter(is_active=True)


class TranslationViewSet(TenantContextMixin, viewsets.ModelViewSet):
    """
    ViewSet for Translations with automatic tenant filtering
    """
    serializer_class = TranslationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Automatically filtered by tenant context"""
        return Translation.objects.all()


class UserPreferenceViewSet(TenantContextMixin, viewsets.ModelViewSet):
    """
    ViewSet for User Preferences with automatic tenant filtering
    """
    serializer_class = UserPreferenceSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Automatically filtered by tenant context and user"""
        return UserPreference.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        """Set user and tenant on creation"""
        tenant = self.get_tenant()
        if not tenant:
            raise PermissionDenied("Tenant context required")
        
        serializer.save(user=self.request.user, tenant=tenant)
