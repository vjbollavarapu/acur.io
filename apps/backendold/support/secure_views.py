"""
Secure ViewSets for Support System with Tenant Isolation
"""

from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.core.exceptions import PermissionDenied
from tenants.middleware import TenantContextMixin
from .models import (
    SupportTicket, TicketComment, KnowledgeBaseArticle, SupportFAQ,
    ServiceLevelAgreement, SupportSurvey, SupportAutomation
)
from .serializers import (
    SupportTicketSerializer, TicketCommentSerializer, KnowledgeBaseArticleSerializer,
    SupportFAQSerializer, ServiceLevelAgreementSerializer, SupportSurveySerializer,
    SupportAutomationSerializer
)


class SupportTicketViewSet(TenantContextMixin, viewsets.ModelViewSet):
    """
    ViewSet for Support Tickets with automatic tenant filtering
    """
    serializer_class = SupportTicketSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Automatically filtered by tenant context"""
        return SupportTicket.objects.all()
    
    def perform_create(self, serializer):
        """Set tenant and user on creation"""
        tenant = self.get_tenant()
        if not tenant:
            raise PermissionDenied("Tenant context required")
        
        serializer.save(
            tenant=tenant,
            created_by=self.request.user
        )
    
    @action(detail=True, methods=['post'])
    def close_ticket(self, request, pk=None):
        """Close a support ticket"""
        ticket = self.get_object()
        ticket.status = 'closed'
        ticket.save(update_fields=['status'])
        return Response({'status': 'ticket closed'})
    
    @action(detail=True, methods=['post'])
    def reopen_ticket(self, request, pk=None):
        """Reopen a support ticket"""
        ticket = self.get_object()
        ticket.status = 'open'
        ticket.save(update_fields=['status'])
        return Response({'status': 'ticket reopened'})


class TicketCommentViewSet(TenantContextMixin, viewsets.ModelViewSet):
    """
    ViewSet for Ticket Comments with automatic tenant filtering
    """
    serializer_class = TicketCommentSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Automatically filtered by tenant context"""
        return TicketComment.objects.all()
    
    def perform_create(self, serializer):
        """Set tenant and user on creation"""
        tenant = self.get_tenant()
        if not tenant:
            raise PermissionDenied("Tenant context required")
        
        serializer.save(
            tenant=tenant,
            author=self.request.user
        )


class KnowledgeBaseArticleViewSet(TenantContextMixin, viewsets.ModelViewSet):
    """
    ViewSet for Knowledge Base Articles with automatic tenant filtering
    """
    serializer_class = KnowledgeBaseArticleSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Automatically filtered by tenant context"""
        return KnowledgeBaseArticle.objects.filter(status='published')
    
    def perform_create(self, serializer):
        """Set tenant and user on creation"""
        tenant = self.get_tenant()
        if not tenant:
            raise PermissionDenied("Tenant context required")
        
        serializer.save(
            tenant=tenant,
            author=self.request.user
        )


class SupportFAQViewSet(TenantContextMixin, viewsets.ModelViewSet):
    """
    ViewSet for Support FAQs with automatic tenant filtering
    """
    serializer_class = SupportFAQSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Automatically filtered by tenant context"""
        return SupportFAQ.objects.filter(is_published=True)
    
    def perform_create(self, serializer):
        """Set tenant and user on creation"""
        tenant = self.get_tenant()
        if not tenant:
            raise PermissionDenied("Tenant context required")
        
        serializer.save(
            tenant=tenant,
            created_by=self.request.user
        )


class ServiceLevelAgreementViewSet(TenantContextMixin, viewsets.ModelViewSet):
    """
    ViewSet for Service Level Agreements with automatic tenant filtering
    """
    serializer_class = ServiceLevelAgreementSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Automatically filtered by tenant context"""
        return ServiceLevelAgreement.objects.filter(is_active=True)
    
    def perform_create(self, serializer):
        """Set tenant on creation"""
        tenant = self.get_tenant()
        if not tenant:
            raise PermissionDenied("Tenant context required")
        
        serializer.save(tenant=tenant)


class SupportSurveyViewSet(TenantContextMixin, viewsets.ModelViewSet):
    """
    ViewSet for Support Surveys with automatic tenant filtering
    """
    serializer_class = SupportSurveySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Automatically filtered by tenant context"""
        return SupportSurvey.objects.filter(is_active=True)
    
    def perform_create(self, serializer):
        """Set tenant on creation"""
        tenant = self.get_tenant()
        if not tenant:
            raise PermissionDenied("Tenant context required")
        
        serializer.save(tenant=tenant)


class SupportAutomationViewSet(TenantContextMixin, viewsets.ModelViewSet):
    """
    ViewSet for Support Automations with automatic tenant filtering
    """
    serializer_class = SupportAutomationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Automatically filtered by tenant context"""
        return SupportAutomation.objects.filter(is_active=True)
    
    def perform_create(self, serializer):
        """Set tenant on creation"""
        tenant = self.get_tenant()
        if not tenant:
            raise PermissionDenied("Tenant context required")
        
        serializer.save(tenant=tenant)
