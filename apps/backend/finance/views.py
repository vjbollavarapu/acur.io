from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum, Avg, Count
from django.utils import timezone
from datetime import datetime, timedelta
from decimal import Decimal
from .models import Revenue, Invoice, Receipt, FinancialMetric
from .serializers import (
    RevenueSerializer, RevenueCreateSerializer,
    InvoiceSerializer, InvoiceCreateSerializer,
    ReceiptSerializer, ReceiptCreateSerializer,
    FinancialMetricSerializer, FinancialMetricCreateSerializer,
    RevenueStatsSerializer, InvoiceStatsSerializer, FinancialDashboardSerializer
)


class RevenueViewSet(viewsets.ModelViewSet):
    """ViewSet for Revenue management"""
    queryset = Revenue.objects.all()
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return RevenueCreateSerializer
        return RevenueSerializer
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Get Revenue statistics"""
        queryset = self.get_queryset()
        
        # Calculate revenue statistics
        total_revenue = queryset.aggregate(total=Sum('amount'))['total'] or Decimal('0')
        
        # Current month revenue
        current_month = timezone.now().replace(day=1)
        monthly_revenue = queryset.filter(month__gte=current_month).aggregate(total=Sum('amount'))['total'] or Decimal('0')
        
        # Growth rate (compare with previous month)
        previous_month = current_month - timedelta(days=1)
        previous_month_revenue = queryset.filter(month__gte=previous_month, month__lt=current_month).aggregate(total=Sum('amount'))['total'] or Decimal('0')
        growth_rate = 0
        if previous_month_revenue > 0:
            growth_rate = float((monthly_revenue - previous_month_revenue) / previous_month_revenue * 100)
        
        # Average deal size
        average_deal_size = queryset.aggregate(avg=Avg('average_deal_size'))['avg'] or Decimal('0')
        
        # Total client count
        client_count = queryset.aggregate(total=Sum('client_count'))['total'] or 0
        
        stats = {
            'total_revenue': total_revenue,
            'monthly_revenue': monthly_revenue,
            'growth_rate': round(growth_rate, 2),
            'average_deal_size': average_deal_size,
            'client_count': client_count
        }
        
        serializer = RevenueStatsSerializer(stats)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def monthly(self, request):
        """Get monthly revenue breakdown"""
        queryset = self.get_queryset().order_by('-month')
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_type(self, request):
        """Get revenue breakdown by type"""
        revenue_type = request.query_params.get('type')
        if revenue_type:
            queryset = self.get_queryset().filter(revenue_type=revenue_type)
        else:
            queryset = self.get_queryset()
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class InvoiceViewSet(viewsets.ModelViewSet):
    """ViewSet for Invoice management"""
    queryset = Invoice.objects.all()
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return InvoiceCreateSerializer
        return InvoiceSerializer
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Get Invoice statistics"""
        queryset = self.get_queryset()
        
        # Calculate invoice statistics
        total_invoices = queryset.count()
        paid_invoices = queryset.filter(status='paid').count()
        pending_invoices = queryset.filter(status='sent').count()
        overdue_invoices = queryset.filter(status='overdue').count()
        
        total_amount = queryset.aggregate(total=Sum('total_amount'))['total'] or Decimal('0')
        paid_amount = queryset.filter(status='paid').aggregate(total=Sum('total_amount'))['total'] or Decimal('0')
        pending_amount = queryset.filter(status='sent').aggregate(total=Sum('total_amount'))['total'] or Decimal('0')
        overdue_amount = queryset.filter(status='overdue').aggregate(total=Sum('total_amount'))['total'] or Decimal('0')
        
        stats = {
            'total_invoices': total_invoices,
            'paid_invoices': paid_invoices,
            'pending_invoices': pending_invoices,
            'overdue_invoices': overdue_invoices,
            'total_amount': total_amount,
            'paid_amount': paid_amount,
            'pending_amount': pending_amount,
            'overdue_amount': overdue_amount
        }
        
        serializer = InvoiceStatsSerializer(stats)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def mark_paid(self, request, pk=None):
        """Mark invoice as paid"""
        invoice = self.get_object()
        invoice.status = 'paid'
        invoice.paid_date = timezone.now().date()
        invoice.payment_method = request.data.get('payment_method', '')
        invoice.save()
        
        return Response({
            'message': f'Invoice {invoice.invoice_number} has been marked as paid',
            'status': 'paid'
        })
    
    @action(detail=True, methods=['post'])
    def send_invoice(self, request, pk=None):
        """Send invoice to client"""
        invoice = self.get_object()
        invoice.status = 'sent'
        invoice.save()
        
        return Response({
            'message': f'Invoice {invoice.invoice_number} has been sent',
            'status': 'sent'
        })
    
    @action(detail=False, methods=['get'])
    def overdue(self, request):
        """Get overdue invoices"""
        today = timezone.now().date()
        queryset = self.get_queryset().filter(
            due_date__lt=today,
            status__in=['sent', 'draft']
        )
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class ReceiptViewSet(viewsets.ModelViewSet):
    """ViewSet for Receipt management"""
    queryset = Receipt.objects.all()
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return ReceiptCreateSerializer
        return ReceiptSerializer
    
    @action(detail=False, methods=['get'])
    def by_category(self, request):
        """Get receipts by category"""
        category = request.query_params.get('category')
        if category:
            queryset = self.get_queryset().filter(category=category)
        else:
            queryset = self.get_queryset()
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def tax_deductible(self, request):
        """Get tax deductible receipts"""
        queryset = self.get_queryset().filter(is_tax_deductible=True)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class FinancialMetricViewSet(viewsets.ModelViewSet):
    """ViewSet for Financial Metric management"""
    queryset = FinancialMetric.objects.all()
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return FinancialMetricCreateSerializer
        return FinancialMetricSerializer
    
    @action(detail=False, methods=['get'])
    def by_type(self, request):
        """Get metrics by type"""
        metric_type = request.query_params.get('type')
        if metric_type:
            queryset = self.get_queryset().filter(metric_type=metric_type)
        else:
            queryset = self.get_queryset()
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class FinancialDashboardViewSet(viewsets.ViewSet):
    """ViewSet for Financial Dashboard"""
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def dashboard(self, request):
        """Get financial dashboard data"""
        # Get revenue stats
        revenue_queryset = Revenue.objects.all()
        revenue_stats = {
            'total_revenue': revenue_queryset.aggregate(total=Sum('amount'))['total'] or Decimal('0'),
            'monthly_revenue': revenue_queryset.filter(month__gte=timezone.now().replace(day=1)).aggregate(total=Sum('amount'))['total'] or Decimal('0'),
            'growth_rate': 0,  # Calculate based on previous month
            'average_deal_size': revenue_queryset.aggregate(avg=Avg('average_deal_size'))['avg'] or Decimal('0'),
            'client_count': revenue_queryset.aggregate(total=Sum('client_count'))['total'] or 0
        }
        
        # Get invoice stats
        invoice_queryset = Invoice.objects.all()
        invoice_stats = {
            'total_invoices': invoice_queryset.count(),
            'paid_invoices': invoice_queryset.filter(status='paid').count(),
            'pending_invoices': invoice_queryset.filter(status='sent').count(),
            'overdue_invoices': invoice_queryset.filter(status='overdue').count(),
            'total_amount': invoice_queryset.aggregate(total=Sum('total_amount'))['total'] or Decimal('0'),
            'paid_amount': invoice_queryset.filter(status='paid').aggregate(total=Sum('total_amount'))['total'] or Decimal('0'),
            'pending_amount': invoice_queryset.filter(status='sent').aggregate(total=Sum('total_amount'))['total'] or Decimal('0'),
            'overdue_amount': invoice_queryset.filter(status='overdue').aggregate(total=Sum('total_amount'))['total'] or Decimal('0')
        }
        
        # Get recent data
        recent_revenue = revenue_queryset.order_by('-month')[:5]
        recent_invoices = invoice_queryset.order_by('-created_at')[:5]
        
        dashboard_data = {
            'revenue_stats': revenue_stats,
            'invoice_stats': invoice_stats,
            'recent_revenue': RevenueSerializer(recent_revenue, many=True).data,
            'recent_invoices': InvoiceSerializer(recent_invoices, many=True).data
        }
        
        serializer = FinancialDashboardSerializer(dashboard_data)
        return Response(serializer.data)