from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.throttling import UserRateThrottle
from django.db.models import Q
from core.views import TenantFilteredViewSet
from core.decorators import feature_flag_required_class
from .models import Notification
from .serializers import NotificationSerializer, NotificationCreateSerializer, MarkReadSerializer
import logging

logger = logging.getLogger(__name__)

@feature_flag_required_class('NOTIFICATIONS')
class NotificationViewSet(TenantFilteredViewSet):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['level', 'is_read']
    search_fields = ['title', 'body']
    ordering_fields = ['created_at', 'level']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Filter notifications for current user and tenant"""
        qs = super().get_queryset()
        
        # Filter by current user (either as recipient or broadcast notifications)
        qs = qs.filter(
            Q(recipient=self.request.user) | Q(recipient__isnull=True)
        )
        
        return qs.select_related('recipient')
    
    @action(detail=False, methods=['post'])
    def mark_read(self, request):
        """
        Mark notifications as read.
        Body: {"ids": ["uuid1", "uuid2", ...]}
        """
        serializer = MarkReadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        notification_ids = serializer.validated_data['ids']
        
        # Ensure user can only mark their own notifications as read
        updated_count = self.get_queryset().filter(
            id__in=notification_ids
        ).update(is_read=True)
        
        logger.info(f"Marked {updated_count} notifications as read for user {request.user.id}")
        
        return Response({
            "message": f"Marked {updated_count} notifications as read",
            "updated_count": updated_count
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['post'], throttle_classes=[UserRateThrottle])
    def send(self, request):
        """
        Send a notification (admin only).
        Body: {
            "title": "Notification Title",
            "body": "Notification body text",
            "level": "INFO|WARN|ALERT",
            "recipient": user_id (optional, null for broadcast),
            "metadata": {...}
        }
        """
        # Check if user has admin permissions
        if not request.user.is_staff:
            return Response(
                {"detail": "Only admin users can send notifications"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        serializer = NotificationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Create notification with tenant context
        notification = serializer.save(
            tenant_id=getattr(request, 'tenant_id', None)
        )
        
        logger.info(f"Admin {request.user.id} created notification {notification.id}")
        
        return Response(
            NotificationSerializer(notification).data,
            status=status.HTTP_201_CREATED
        )
    
    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        """
        Get count of unread notifications for current user.
        """
        count = self.get_queryset().filter(is_read=False).count()
        
        return Response({
            "unread_count": count
        }, status=status.HTTP_200_OK)