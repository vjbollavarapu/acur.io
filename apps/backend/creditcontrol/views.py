"""
Credit Control views for managing overdue invoices and credit actions.

Provides API endpoints for overdue invoice management and credit control actions.
"""

from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import timedelta
from django.db import transaction
import logging

from core.views import TenantFilteredViewSet
from .models import OverdueInvoice, CreditAction
from .serializers import (
    OverdueInvoiceSerializer, OverdueInvoiceCreateSerializer,
    CreditActionSerializer, CreditActionCreateSerializer
)
from reconciliation.models import Invoice

logger = logging.getLogger(__name__)


class OverdueInvoiceViewSet(TenantFilteredViewSet):
    """
    ViewSet for managing overdue invoices.
    
    Provides CRUD operations for overdue invoices with tenant isolation.
    """
    queryset = OverdueInvoice.objects.all()
    serializer_class = OverdueInvoiceSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'customer']
    search_fields = ['invoice_no', 'customer']
    ordering_fields = ['due_date', 'days_overdue', 'amount', 'created_at']
    ordering = ['-days_overdue', '-due_date']

    def get_serializer_class(self):
        if self.action == 'create':
            return OverdueInvoiceCreateSerializer
        return OverdueInvoiceSerializer

    # Let the base class handle tenant_id setting

    @action(detail=False, methods=['get'])
    def overdue(self, request):
        """
        GET /api/v1/creditcontrol/overdue/
        
        Query Invoices (from reconciliation module) where status="unpaid" and due_date < today.
        Compute days_overdue.
        Create or update OverdueInvoice entries.
        Return list of pending overdue invoices.
        """
        try:
            # Get tenant_id from request (set by middleware or header)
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

            # Query unpaid invoices that are overdue
            # For this demo, we'll consider invoices overdue if they're more than 30 days old
            today = timezone.now().date()
            thirty_days_ago = today - timedelta(days=30)
            overdue_invoices = Invoice.objects.filter(
                tenant_id=tenant_id,
                status="unpaid",
                issue_date__lt=thirty_days_ago
            )

            created_count = 0
            updated_count = 0
            overdue_list = []

            for invoice in overdue_invoices:
                # Calculate due date (30 days from issue date) and days overdue
                due_date = invoice.issue_date + timedelta(days=30)
                days_overdue = max(0, (today - due_date).days)
                
                # Create or update OverdueInvoice
                overdue_invoice, created = OverdueInvoice.objects.update_or_create(
                    tenant_id=tenant_id,
                    invoice_no=invoice.invoice_no,
                    defaults={
                        'customer': invoice.customer,
                        'amount': invoice.amount,
                        'due_date': due_date,
                        'days_overdue': days_overdue,
                        'status': 'pending'  # Always set to pending for new entries
                    }
                )
                
                if created:
                    created_count += 1
                else:
                    updated_count += 1
                
                overdue_list.append(OverdueInvoiceSerializer(overdue_invoice).data)

            return Response({
                "message": f"Processed {len(overdue_invoices)} overdue invoices",
                "created": created_count,
                "updated": updated_count,
                "overdue_invoices": overdue_list
            })

        except Exception as e:
            logger.error(f"Error processing overdue invoices: {e}", exc_info=True)
            return Response(
                {"error": f"Failed to process overdue invoices: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=False, methods=['post'])
    def send_reminders(self, request):
        """
        POST /api/v1/creditcontrol/send-reminders/
        
        Loop through pending OverdueInvoices.
        Generate and send reminder emails (Celery async) using tenant mail settings.
        Update status="reminded" and log CreditAction(action_type="REMINDER").
        """
        try:
            # Get tenant_id from request (set by middleware or header)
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

            # Get pending overdue invoices
            pending_invoices = OverdueInvoice.objects.filter(
                tenant_id=tenant_id,
                status="pending"
            )

            if not pending_invoices.exists():
                return Response({
                    "message": "No pending overdue invoices found",
                    "reminders_sent": 0
                })

            reminders_sent = 0
            failed_reminders = 0

            for invoice in pending_invoices:
                try:
                    # Send reminder email via Celery
                    from core.tasks import send_invoice_reminder
                    send_invoice_reminder.delay(str(invoice.id))
                    
                    # Update status to reminded
                    invoice.status = "reminded"
                    invoice.save()
                    
                    # Log the action
                    CreditAction.objects.create(
                        tenant_id=tenant_id,
                        invoice=invoice,
                        action_type="REMINDER",
                        notes=f"Reminder email sent for invoice {invoice.invoice_no}"
                    )
                    
                    reminders_sent += 1
                    
                except Exception as e:
                    logger.error(f"Failed to send reminder for invoice {invoice.invoice_no}: {e}")
                    failed_reminders += 1
                    continue

            return Response({
                "message": f"Reminder process completed",
                "reminders_sent": reminders_sent,
                "failed_reminders": failed_reminders,
                "total_pending": pending_invoices.count()
            })

        except Exception as e:
            logger.error(f"Error sending reminders: {e}", exc_info=True)
            return Response(
                {"error": f"Failed to send reminders: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=False, methods=['post'])
    def escalate(self, request):
        """
        POST /api/v1/creditcontrol/escalate/
        
        For invoices still unpaid after 14 days post-reminder, create CreditAction(action_type="ESCALATION").
        Optionally notify compliance manager or admin email.
        """
        try:
            # Get tenant_id from request (set by middleware or header)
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

            # Find invoices that were reminded 14+ days ago and are still not resolved
            cutoff_date = timezone.now().date() - timedelta(days=14)
            escalated_invoices = OverdueInvoice.objects.filter(
                tenant_id=tenant_id,
                status="reminded",
                updated_at__date__lte=cutoff_date
            )

            if not escalated_invoices.exists():
                return Response({
                    "message": "No invoices eligible for escalation",
                    "escalations_created": 0
                })

            escalations_created = 0

            for invoice in escalated_invoices:
                try:
                    # Create escalation action
                    CreditAction.objects.create(
                        tenant_id=tenant_id,
                        invoice=invoice,
                        action_type="ESCALATION",
                        notes=f"Escalated after 14+ days since reminder for invoice {invoice.invoice_no}"
                    )
                    
                    # Update status to escalated
                    invoice.status = "escalated"
                    invoice.save()
                    
                    escalations_created += 1
                    
                except Exception as e:
                    logger.error(f"Failed to escalate invoice {invoice.invoice_no}: {e}")
                    continue

            return Response({
                "message": f"Escalation process completed",
                "escalations_created": escalations_created,
                "total_eligible": escalated_invoices.count()
            })

        except Exception as e:
            logger.error(f"Error escalating invoices: {e}", exc_info=True)
            return Response(
                {"error": f"Failed to escalate invoices: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get summary statistics for overdue invoices"""
        queryset = self.filter_queryset(self.get_queryset())
        
        total_amount = queryset.aggregate(total=Sum('amount'))['total'] or 0
        total_count = queryset.count()
        
        # Status breakdown
        status_breakdown = {}
        status_choices = OverdueInvoice._meta.get_field('status').choices
        if status_choices:
            for status, _ in status_choices:
                count = queryset.filter(status=status).count()
                amount = queryset.filter(status=status).aggregate(total=Sum('amount'))['total'] or 0
                status_breakdown[status] = {'count': count, 'amount': float(amount)}
        
        # Age breakdown
        age_breakdown = {
            '0-30_days': queryset.filter(days_overdue__lte=30).count(),
            '31-60_days': queryset.filter(days_overdue__range=[31, 60]).count(),
            '61-90_days': queryset.filter(days_overdue__range=[61, 90]).count(),
            '90_plus_days': queryset.filter(days_overdue__gt=90).count(),
        }
        
        # Top customers by overdue amount
        top_customers = queryset.values('customer').annotate(
            total_amount=Sum('amount'),
            invoice_count=Count('id')
        ).order_by('-total_amount')[:5]
        
        return Response({
            'total_amount': float(total_amount),
            'total_count': total_count,
            'status_breakdown': status_breakdown,
            'age_breakdown': age_breakdown,
            'top_customers': list(top_customers)
        })

    @action(detail=True, methods=['post'])
    def add_action(self, request, pk=None):
        """Add a credit action to an overdue invoice"""
        invoice = self.get_object()
        
        serializer = CreditActionCreateSerializer(data=request.data)
        if serializer.is_valid():
            # Set the invoice and tenant
            action = serializer.save(
                invoice=invoice,
                tenant_id=invoice.tenant_id
            )
            
            # Update invoice status based on action type
            if action.action_type == 'REMINDER':
                invoice.status = 'reminded'
            elif action.action_type == 'ESCALATION':
                invoice.status = 'escalated'
            invoice.save()
            
            return Response(
                CreditActionSerializer(action).data,
                status=status.HTTP_201_CREATED
            )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    def mark_resolved(self, request, pk=None):
        """Mark an overdue invoice as resolved"""
        invoice = self.get_object()
        invoice.status = 'resolved'
        invoice.save()
        
        # Add a note action
        CreditAction.objects.create(
            invoice=invoice,
            action_type='NOTE',
            notes=request.data.get('notes', 'Marked as resolved'),
            tenant_id=invoice.tenant_id
        )
        
        return Response(
            OverdueInvoiceSerializer(invoice).data,
            status=status.HTTP_200_OK
        )

    @action(detail=False, methods=['get'])
    def overdue_analysis(self, request):
        """Get detailed overdue analysis"""
        queryset = self.filter_queryset(self.get_queryset())
        
        # Calculate aging buckets
        aging_buckets = {
            '0-30': queryset.filter(days_overdue__lte=30),
            '31-60': queryset.filter(days_overdue__range=[31, 60]),
            '61-90': queryset.filter(days_overdue__range=[61, 90]),
            '90+': queryset.filter(days_overdue__gt=90),
        }
        
        analysis = {}
        for bucket, qs in aging_buckets.items():
            count = qs.count()
            amount = qs.aggregate(total=Sum('amount'))['total'] or 0
            analysis[bucket] = {
                'count': count,
                'amount': float(amount),
                'percentage': (count / queryset.count() * 100) if queryset.count() > 0 else 0
            }
        
        # Recent actions (last 7 days)
        recent_actions = CreditAction.objects.filter(
            invoice__in=queryset,
            executed_at__gte=timezone.now() - timedelta(days=7)
        ).count()
        
        return Response({
            'aging_analysis': analysis,
            'recent_actions': recent_actions,
            'total_overdue': queryset.count(),
            'total_amount': float(queryset.aggregate(total=Sum('amount'))['total'] or 0)
        })


class CreditActionViewSet(TenantFilteredViewSet):
    """
    ViewSet for managing credit actions.
    
    Provides CRUD operations for credit actions with tenant isolation.
    """
    queryset = CreditAction.objects.all()
    serializer_class = CreditActionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['action_type', 'invoice']
    search_fields = ['notes', 'invoice__invoice_no', 'invoice__customer']
    ordering_fields = ['executed_at', 'action_type']
    ordering = ['-executed_at']

    def get_serializer_class(self):
        if self.action == 'create':
            return CreditActionCreateSerializer
        return CreditActionSerializer

    # Let the base class handle tenant_id setting

    @action(detail=False, methods=['get'])
    def recent_activity(self, request):
        """Get recent credit control activity"""
        queryset = self.filter_queryset(self.get_queryset())
        
        # Last 30 days activity
        recent_actions = queryset.filter(
            executed_at__gte=timezone.now() - timedelta(days=30)
        ).order_by('-executed_at')[:20]
        
        # Action type breakdown
        action_breakdown = {}
        for action_type, _ in CreditAction.ACTION_TYPE_CHOICES:
            count = queryset.filter(action_type=action_type).count()
            action_breakdown[action_type] = count
        
        return Response({
            'recent_actions': CreditActionSerializer(recent_actions, many=True).data,
            'action_breakdown': action_breakdown,
            'total_actions': queryset.count()
        })