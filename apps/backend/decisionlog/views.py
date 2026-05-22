"""
Decision Log views for API endpoints.

Provides API endpoints for recording and retrieving decision logs.
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from django.utils import timezone
from datetime import timedelta
import logging

from core.views import TenantFilteredViewSet
from core.decorators import feature_flag_required_class, feature_flag_required
from .models import DecisionLog
from .serializers import DecisionLogSerializer, DecisionLogCreateSerializer

logger = logging.getLogger(__name__)


@feature_flag_required_class('LEARNING_LOOP')
class DecisionLogViewSet(TenantFilteredViewSet):
    """
    ViewSet for managing decision logs.
    
    Provides CRUD operations for decision logs with tenant isolation.
    """
    queryset = DecisionLog.objects.all()
    serializer_class = DecisionLogSerializer
    permission_classes = [IsAuthenticated]
    ordering = ['-created_at']

    def get_serializer_class(self):
        if self.action == 'create':
            return DecisionLogCreateSerializer
        return DecisionLogSerializer

    def perform_create(self, serializer):
        """Set tenant_id and acted_by when creating new decision logs."""
        # Get tenant_id from request context
        tenant_id = getattr(self.request, 'tenant_id', None)
        
        # If not set by middleware, try to extract from header
        if not tenant_id:
            tenant_header = self.request.META.get('HTTP_X_TENANT_ID')
            if tenant_header:
                try:
                    import uuid
                    tenant_id = uuid.UUID(tenant_header)
                except ValueError:
                    pass
        
        # If still not found, try to get from user's membership
        if not tenant_id:
            from accounts.models import Membership
            membership = Membership.objects.filter(
                user=self.request.user,
                is_active=True
            ).first()
            if membership:
                tenant_id = membership.tenant_id
        
        if tenant_id:
            serializer.save(
                tenant_id=tenant_id,
                acted_by=self.request.user,
                created_by=self.request.user
            )
        else:
            raise ValueError("No tenant_id found in request")

    @action(detail=False, methods=['post'])
    def record(self, request):
        """
        POST /api/v1/decisionlog/record/
        
        Record a new decision based on an advisory insight.
        Payload: { insight_id, category, action_taken, result }
        """
        try:
            serializer = DecisionLogCreateSerializer(data=request.data)
            if serializer.is_valid():
                # Get tenant_id from request context
                tenant_id = getattr(request, 'tenant_id', None)
                
                # If not set by middleware, try to extract from header
                if not tenant_id:
                    tenant_header = request.META.get('HTTP_X_TENANT_ID')
                    if tenant_header:
                        try:
                            import uuid
                            tenant_id = uuid.UUID(tenant_header)
                        except ValueError:
                            pass
                
                # If still not found, try to get from user's membership
                if not tenant_id:
                    from accounts.models import Membership
                    membership = Membership.objects.filter(
                        user=request.user,
                        is_active=True
                    ).first()
                    if membership:
                        tenant_id = membership.tenant_id
                
                if not tenant_id:
                    return Response(
                        {"error": "No tenant context available"},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                # Create the decision log entry
                decision_log = serializer.save(
                    tenant_id=tenant_id,
                    acted_by=request.user,
                    created_by=request.user
                )

                # Return the created entry with full details
                response_serializer = DecisionLogSerializer(decision_log)
                return Response(
                    response_serializer.data,
                    status=status.HTTP_201_CREATED
                )
            
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            logger.error(f"Error recording decision: {e}", exc_info=True)
            return Response(
                {"error": f"Failed to record decision: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=False, methods=['get'])
    def history(self, request):
        """
        GET /api/v1/decisionlog/history/
        
        Get the last 30 decisions for the current tenant.
        """
        try:
            # Get tenant_id from request context
            tenant_id = getattr(request, 'tenant_id', None)
            
            # If not set by middleware, try to extract from header
            if not tenant_id:
                tenant_header = request.META.get('HTTP_X_TENANT_ID')
                if tenant_header:
                    try:
                        import uuid
                        tenant_id = uuid.UUID(tenant_header)
                    except ValueError:
                        pass
            
            # If still not found, try to get from user's membership
            if not tenant_id:
                from accounts.models import Membership
                membership = Membership.objects.filter(
                    user=request.user,
                    is_active=True
                ).first()
                if membership:
                    tenant_id = membership.tenant_id
            
            if not tenant_id:
                return Response(
                    {"error": "No tenant context available"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Get the last 30 decisions for this tenant
            decisions = DecisionLog.objects.filter(
                tenant_id=tenant_id
            ).order_by('-created_at')[:30]

            serializer = DecisionLogSerializer(decisions, many=True)
            return Response({
                'decisions': serializer.data,
                'count': decisions.count()
            })

        except Exception as e:
            logger.error(f"Error retrieving decision history: {e}", exc_info=True)
            return Response(
                {"error": f"Failed to retrieve decision history: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@feature_flag_required_class('EXPORTS')
class DecisionLogExportView(APIView):
    """
    Export endpoint for decision logs.
    
    Supports both CSV and PDF export formats.
    GET /api/v1/decisionlog/export.csv?days=90
    GET /api/v1/decisionlog/export.pdf?days=90
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request, *args, **kwargs):
        try:
            # Get tenant ID from user's active membership
            from accounts.models import Membership
            membership = Membership.objects.filter(
                user=request.user,
                is_active=True
            ).first()
            
            if not membership:
                return Response(
                    {"error": "No active tenant membership found"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            tenant_id = membership.tenant_id
            
            # Get days parameter (default 90)
            days = int(request.query_params.get('days', 90))
            
            # Import the exporters
            from reports.exporters import decisions_to_csv, decisions_to_pdf
            
            # Determine format from URL path
            if request.path.endswith('.csv'):
                return decisions_to_csv(tenant_id, days)
            elif request.path.endswith('.pdf'):
                return decisions_to_pdf(tenant_id, days)
            else:
                return Response(
                    {"error": "Invalid export format. Use .csv or .pdf"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
        except Exception as e:
            logger.error(f"Error exporting decision logs: {e}", exc_info=True)
            return Response(
                {"error": f"Export failed: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )