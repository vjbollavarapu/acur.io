from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.utils import timezone
from datetime import timedelta
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiTypes

from .models import WaitlistEntry
from .serializers import (
    WaitlistEntrySerializer, 
    WaitlistEntryCreateSerializer, 
    WaitlistStatsSerializer
)


class WaitlistEntryCreateView(generics.CreateAPIView):
    """Create a new waitlist entry"""
    
    permission_classes = [AllowAny]
    serializer_class = WaitlistEntryCreateSerializer
    
    @extend_schema(
        summary="Join Waitlist",
        description="Add email and company to the waitlist for early access",
        tags=["Public"]
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Get the next position
        next_position = WaitlistEntry.objects.count() + 1
        
        # Create the waitlist entry
        waitlist_entry = serializer.save(position=next_position)
        
        # Return success response with position
        return Response({
            'success': True,
            'message': 'Successfully joined the waitlist!',
            'position': waitlist_entry.position,
            'total_count': WaitlistEntry.get_total_count(),
            'data': WaitlistEntrySerializer(waitlist_entry).data
        }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([AllowAny])
@extend_schema(
    summary="Get Waitlist Statistics",
    description="Get public waitlist statistics",
    tags=["Public"]
)
def waitlist_stats(request):
    """Get waitlist statistics for public display"""
    
    total_count = WaitlistEntry.get_total_count()
    pending_count = WaitlistEntry.get_pending_count()
    confirmed_count = WaitlistEntry.objects.filter(status='confirmed').count()
    invited_count = WaitlistEntry.objects.filter(status='invited').count()
    converted_count = WaitlistEntry.objects.filter(status='converted').count()
    
    # Recent signups (last 7 days)
    week_ago = timezone.now() - timedelta(days=7)
    recent_signups = WaitlistEntry.objects.filter(created_at__gte=week_ago).count()
    
    stats = {
        'total_count': total_count,
        'pending_count': pending_count,
        'confirmed_count': confirmed_count,
        'invited_count': invited_count,
        'converted_count': converted_count,
        'recent_signups': recent_signups,
    }
    
    serializer = WaitlistStatsSerializer(stats)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([AllowAny])
@extend_schema(
    summary="Check Waitlist Status",
    description="Check if an email is already on the waitlist",
    tags=["Public"],
    parameters=[
        OpenApiParameter(
            name='email',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            description='Email address to check',
            required=True
        )
    ]
)
def check_waitlist_status(request):
    """Check if an email is already on the waitlist"""
    
    email = request.query_params.get('email')
    if not email:
        return Response(
            {'error': 'Email parameter is required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        waitlist_entry = WaitlistEntry.objects.get(email=email)
        return Response({
            'exists': True,
            'position': waitlist_entry.position,
            'status': waitlist_entry.status,
            'created_at': waitlist_entry.created_at,
            'company': waitlist_entry.company
        })
    except WaitlistEntry.DoesNotExist:
        return Response({
            'exists': False
        })


class WaitlistEntryListView(generics.ListAPIView):
    """List waitlist entries (admin only)"""
    
    queryset = WaitlistEntry.objects.all()
    serializer_class = WaitlistEntrySerializer
    
    @extend_schema(
        summary="List Waitlist Entries",
        description="Get all waitlist entries (admin only)",
        tags=["Admin"]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
