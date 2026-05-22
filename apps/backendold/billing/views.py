from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q, Count, Sum, Avg, F
from django.utils import timezone
from datetime import timedelta, datetime
from decimal import Decimal
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiTypes

from .models import (
    SubscriptionPlan, TenantSubscription, BillingTransaction, 
    Commission, UsageMetrics, SystemAnalytics
)
from .serializers import (
    SubscriptionPlanSerializer, TenantSubscriptionSerializer,
    BillingTransactionSerializer, CommissionSerializer,
    UsageMetricsSerializer, SystemAnalyticsSerializer,
    BillingStatsSerializer, CommissionStatsSerializer,
    UsageStatsSerializer, RevenueTrendSerializer,
    TenantUsageSerializer, PartnerPerformanceSerializer
)
from .stripe_service import StripeService
from .analytics_service import AnalyticsService


class SubscriptionPlanListView(generics.ListCreateAPIView):
    """List and create subscription plans"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = SubscriptionPlanSerializer
    
    def get_queryset(self):
        return SubscriptionPlan.objects.filter(is_active=True, is_public=True)
    
    @extend_schema(
        summary="List Subscription Plans",
        description="Get available subscription plans",
        tags=["Billing"]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class TenantSubscriptionView(generics.RetrieveUpdateAPIView):
    """Get and update tenant subscription"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = TenantSubscriptionSerializer
    
    def get_object(self):
        return TenantSubscription.objects.get(tenant=self.request.user.tenant)
    
    @extend_schema(
        summary="Get Tenant Subscription",
        description="Get current tenant subscription details",
        tags=["Billing"]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    @extend_schema(
        summary="Update Tenant Subscription",
        description="Update tenant subscription plan",
        tags=["Billing"]
    )
    def put(self, request, *args, **kwargs):
        return super().put(request, *args, **kwargs)


class BillingTransactionListView(generics.ListAPIView):
    """List billing transactions for tenant"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = BillingTransactionSerializer
    
    def get_queryset(self):
        return BillingTransaction.objects.filter(
            tenant=self.request.user.tenant
        ).order_by('-transaction_date')
    
    @extend_schema(
        summary="List Billing Transactions",
        description="Get billing transaction history for tenant",
        tags=["Billing"]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class CommissionListView(generics.ListAPIView):
    """List commissions for partner"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CommissionSerializer
    
    def get_queryset(self):
        return Commission.objects.filter(
            partner_tenant=self.request.user.tenant
        ).order_by('-earned_date')
    
    @extend_schema(
        summary="List Partner Commissions",
        description="Get commission history for partner",
        tags=["Billing"]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class UsageMetricsListView(generics.ListAPIView):
    """List usage metrics for tenant"""
    
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UsageMetricsSerializer
    
    def get_queryset(self):
        queryset = UsageMetrics.objects.filter(tenant=self.request.user.tenant)
        
        # Filter by metric type if specified
        metric_type = self.request.query_params.get('metric_type')
        if metric_type:
            queryset = queryset.filter(metric_type=metric_type)
        
        # Filter by date range if specified
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        
        if start_date:
            queryset = queryset.filter(period_start__gte=start_date)
        if end_date:
            queryset = queryset.filter(period_end__lte=end_date)
        
        return queryset.order_by('-recorded_at')
    
    @extend_schema(
        summary="List Usage Metrics",
        description="Get usage metrics for tenant",
        tags=["Analytics"],
        parameters=[
            OpenApiParameter(
                name='metric_type',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description='Filter by metric type'
            ),
            OpenApiParameter(
                name='start_date',
                type=OpenApiTypes.DATE,
                location=OpenApiParameter.QUERY,
                description='Filter by start date'
            ),
            OpenApiParameter(
                name='end_date',
                type=OpenApiTypes.DATE,
                location=OpenApiParameter.QUERY,
                description='Filter by end date'
            )
        ]
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
@extend_schema(
    summary="Get Billing Statistics",
    description="Get comprehensive billing statistics",
    tags=["Analytics"]
)
def billing_stats(request):
    """Get billing statistics for admin users"""
    
    if not request.user.role in ['SuperAdmin', 'PartnerAdmin']:
        return Response(
            {'error': 'Insufficient permissions'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Calculate billing statistics
    total_revenue = BillingTransaction.objects.filter(
        status='completed'
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
    
    # Monthly recurring revenue
    active_subscriptions = TenantSubscription.objects.filter(status='active')
    mrr = sum(sub.plan.base_price for sub in active_subscriptions)
    
    # Churn rate calculation
    total_subscriptions = TenantSubscription.objects.count()
    cancelled_subscriptions = TenantSubscription.objects.filter(
        status='cancelled'
    ).count()
    churn_rate = (cancelled_subscriptions / total_subscriptions * 100) if total_subscriptions > 0 else 0
    
    # Average revenue per user
    total_users = sum(sub.tenant.users.count() for sub in active_subscriptions)
    arpu = total_revenue / total_users if total_users > 0 else Decimal('0')
    
    # Transaction statistics
    total_transactions = BillingTransaction.objects.count()
    successful_transactions = BillingTransaction.objects.filter(status='completed').count()
    failed_transactions = BillingTransaction.objects.filter(status='failed').count()
    
    stats = {
        'total_revenue': total_revenue,
        'monthly_recurring_revenue': mrr,
        'active_subscriptions': active_subscriptions.count(),
        'churn_rate': round(churn_rate, 2),
        'average_revenue_per_user': arpu,
        'total_transactions': total_transactions,
        'successful_transactions': successful_transactions,
        'failed_transactions': failed_transactions,
    }
    
    serializer = BillingStatsSerializer(stats)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
@extend_schema(
    summary="Get Commission Statistics",
    description="Get commission statistics for partners",
    tags=["Analytics"]
)
def commission_stats(request):
    """Get commission statistics"""
    
    if request.user.role == 'SuperAdmin':
        # System-wide commission stats
        total_commissions = Commission.objects.filter(status='paid').aggregate(
            total=Sum('amount')
        )['total'] or Decimal('0')
        
        pending_commissions = Commission.objects.filter(status='pending').aggregate(
            total=Sum('amount')
        )['total'] or Decimal('0')
        
        total_partners = Commission.objects.values('partner_tenant').distinct().count()
        active_partners = Commission.objects.filter(
            earned_date__gte=timezone.now() - timedelta(days=30)
        ).values('partner_tenant').distinct().count()
        
        avg_commission_rate = Commission.objects.aggregate(
            avg=Avg('percentage')
        )['avg'] or 0
        
        # Top partner
        top_partner_data = Commission.objects.filter(status='paid').values(
            'partner_tenant__name'
        ).annotate(
            total_earnings=Sum('amount')
        ).order_by('-total_earnings').first()
        
        top_partner = top_partner_data['partner_tenant__name'] if top_partner_data else 'N/A'
        top_partner_earnings = top_partner_data['total_earnings'] if top_partner_data else Decimal('0')
        
    elif request.user.role == 'PartnerAdmin':
        # Partner-specific commission stats
        partner_tenant = request.user.tenant
        
        total_commissions = Commission.objects.filter(
            partner_tenant=partner_tenant,
            status='paid'
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
        
        pending_commissions = Commission.objects.filter(
            partner_tenant=partner_tenant,
            status='pending'
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
        
        total_partners = 1  # Current partner
        active_partners = 1 if Commission.objects.filter(
            partner_tenant=partner_tenant,
            earned_date__gte=timezone.now() - timedelta(days=30)
        ).exists() else 0
        
        avg_commission_rate = Commission.objects.filter(
            partner_tenant=partner_tenant
        ).aggregate(avg=Avg('percentage'))['avg'] or 0
        
        top_partner = partner_tenant.name
        top_partner_earnings = total_commissions
        
    else:
        return Response(
            {'error': 'Insufficient permissions'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    stats = {
        'total_commissions_paid': total_commissions,
        'pending_commissions': pending_commissions,
        'total_partners': total_partners,
        'active_partners': active_partners,
        'average_commission_rate': round(avg_commission_rate, 2),
        'top_partner': top_partner,
        'top_partner_earnings': top_partner_earnings,
    }
    
    serializer = CommissionStatsSerializer(stats)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
@extend_schema(
    summary="Get Usage Statistics",
    description="Get usage statistics for analytics",
    tags=["Analytics"]
)
def usage_stats(request):
    """Get usage statistics"""
    
    if request.user.role == 'SuperAdmin':
        # System-wide usage stats
        total_api_calls = UsageMetrics.objects.filter(
            metric_type='api_calls'
        ).aggregate(total=Sum('value'))['total'] or 0
        
        total_reports = UsageMetrics.objects.filter(
            metric_type='reports_generated'
        ).aggregate(total=Sum('value'))['total'] or 0
        
        total_data_processed = UsageMetrics.objects.filter(
            metric_type='data_processed'
        ).aggregate(total=Sum('value'))['total'] or Decimal('0')
        
        total_storage = UsageMetrics.objects.filter(
            metric_type='storage_used'
        ).aggregate(total=Sum('value'))['total'] or Decimal('0')
        
        active_users = UsageMetrics.objects.filter(
            metric_type='users_active',
            period_end__gte=timezone.now() - timedelta(days=1)
        ).aggregate(total=Sum('value'))['total'] or 0
        
        active_integrations = UsageMetrics.objects.filter(
            metric_type='integrations_synced',
            period_end__gte=timezone.now() - timedelta(days=1)
        ).aggregate(total=Sum('value'))['total'] or 0
        
        # Average usage per tenant
        tenant_count = UsageMetrics.objects.values('tenant').distinct().count()
        avg_usage = total_api_calls / tenant_count if tenant_count > 0 else 0
        
    else:
        # Tenant-specific usage stats
        tenant = request.user.tenant
        
        total_api_calls = UsageMetrics.objects.filter(
            tenant=tenant,
            metric_type='api_calls'
        ).aggregate(total=Sum('value'))['total'] or 0
        
        total_reports = UsageMetrics.objects.filter(
            tenant=tenant,
            metric_type='reports_generated'
        ).aggregate(total=Sum('value'))['total'] or 0
        
        total_data_processed = UsageMetrics.objects.filter(
            tenant=tenant,
            metric_type='data_processed'
        ).aggregate(total=Sum('value'))['total'] or Decimal('0')
        
        total_storage = UsageMetrics.objects.filter(
            tenant=tenant,
            metric_type='storage_used'
        ).aggregate(total=Sum('value'))['total'] or Decimal('0')
        
        active_users = UsageMetrics.objects.filter(
            tenant=tenant,
            metric_type='users_active',
            period_end__gte=timezone.now() - timedelta(days=1)
        ).aggregate(total=Sum('value'))['total'] or 0
        
        active_integrations = UsageMetrics.objects.filter(
            tenant=tenant,
            metric_type='integrations_synced',
            period_end__gte=timezone.now() - timedelta(days=1)
        ).aggregate(total=Sum('value'))['total'] or 0
        
        avg_usage = total_api_calls
    
    stats = {
        'total_api_calls': total_api_calls,
        'total_reports_generated': total_reports,
        'total_data_processed': total_data_processed,
        'total_storage_used': total_storage,
        'active_users': active_users,
        'active_integrations': active_integrations,
        'average_usage_per_tenant': avg_usage,
    }
    
    serializer = UsageStatsSerializer(stats)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
@extend_schema(
    summary="Get Revenue Trends",
    description="Get revenue trend data for charts",
    tags=["Analytics"]
)
def revenue_trends(request):
    """Get revenue trend data"""
    
    if not request.user.role in ['SuperAdmin', 'PartnerAdmin']:
        return Response(
            {'error': 'Insufficient permissions'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Get revenue data for last 12 months
    end_date = timezone.now()
    start_date = end_date - timedelta(days=365)
    
    # Group by month
    monthly_data = []
    current_date = start_date.replace(day=1)
    
    while current_date <= end_date:
        month_start = current_date
        month_end = (current_date + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        
        # Calculate revenue for this month
        revenue = BillingTransaction.objects.filter(
            status='completed',
            transaction_date__gte=month_start,
            transaction_date__lte=month_end
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
        
        # Count subscriptions
        subscriptions = TenantSubscription.objects.filter(
            current_period_start__lte=month_end,
            current_period_end__gte=month_start
        ).count()
        
        # Count churn
        churn = TenantSubscription.objects.filter(
            status='cancelled',
            updated_at__gte=month_start,
            updated_at__lte=month_end
        ).count()
        
        # Count new customers
        new_customers = TenantSubscription.objects.filter(
            created_at__gte=month_start,
            created_at__lte=month_end
        ).count()
        
        monthly_data.append({
            'period': current_date.strftime('%Y-%m'),
            'revenue': revenue,
            'subscriptions': subscriptions,
            'churn': churn,
            'new_customers': new_customers,
        })
        
        # Move to next month
        if current_date.month == 12:
            current_date = current_date.replace(year=current_date.year + 1, month=1)
        else:
            current_date = current_date.replace(month=current_date.month + 1)
    
    serializer = RevenueTrendSerializer(monthly_data, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
@extend_schema(
    summary="Get Tenant Usage Analytics",
    description="Get usage analytics for all tenants",
    tags=["Analytics"]
)
def tenant_usage_analytics(request):
    """Get tenant usage analytics"""
    
    if request.user.role != 'SuperAdmin':
        return Response(
            {'error': 'Insufficient permissions'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Get all active subscriptions
    subscriptions = TenantSubscription.objects.filter(status='active').select_related('tenant', 'plan')
    
    usage_data = []
    for subscription in subscriptions:
        tenant = subscription.tenant
        plan = subscription.plan
        
        # Get current usage
        current_usage = subscription.current_usage or {}
        
        # Calculate usage percentage
        usage_percentage = 0
        if plan.max_api_calls and current_usage.get('api_calls', 0) > 0:
            usage_percentage = (current_usage['api_calls'] / plan.max_api_calls) * 100
        
        # Calculate overage
        overage_amount = Decimal('0')
        if usage_percentage > 100:
            overage = current_usage.get('api_calls', 0) - plan.max_api_calls
            overage_amount = overage * Decimal('0.01')  # $0.01 per overage call
        
        # Get last activity
        last_activity = SystemAnalytics.objects.filter(
            tenant=tenant
        ).order_by('-timestamp').first()
        
        usage_data.append({
            'tenant_id': tenant.id,
            'tenant_name': tenant.name,
            'plan_name': plan.name,
            'current_usage': current_usage,
            'usage_percentage': round(usage_percentage, 2),
            'overage_amount': overage_amount,
            'last_activity': last_activity.timestamp if last_activity else None,
        })
    
    serializer = TenantUsageSerializer(usage_data, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
@extend_schema(
    summary="Get Partner Performance",
    description="Get partner performance analytics",
    tags=["Analytics"]
)
def partner_performance(request):
    """Get partner performance analytics"""
    
    if request.user.role != 'SuperAdmin':
        return Response(
            {'error': 'Insufficient permissions'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    # Get all partners with commissions
    partners = Commission.objects.values('partner_tenant').distinct()
    
    performance_data = []
    for partner_data in partners:
        partner_tenant_id = partner_data['partner_tenant']
        partner_tenant = Tenant.objects.get(id=partner_tenant_id)
        
        # Calculate total earnings
        total_earnings = Commission.objects.filter(
            partner_tenant=partner_tenant,
            status='paid'
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
        
        # Count clients referred
        clients_referred = Commission.objects.filter(
            partner_tenant=partner_tenant
        ).values('client_tenant').distinct().count()
        
        # Count active clients
        active_clients = Commission.objects.filter(
            partner_tenant=partner_tenant,
            earned_date__gte=timezone.now() - timedelta(days=30)
        ).values('client_tenant').distinct().count()
        
        # Get average commission rate
        avg_commission_rate = Commission.objects.filter(
            partner_tenant=partner_tenant
        ).aggregate(avg=Avg('percentage'))['avg'] or 0
        
        # Get last payment
        last_payment = Commission.objects.filter(
            partner_tenant=partner_tenant,
            status='paid'
        ).order_by('-paid_date').first()
        
        # Calculate performance score
        performance_score = min(100, (total_earnings / 1000) + (clients_referred * 10))
        
        performance_data.append({
            'partner_id': partner_tenant.id,
            'partner_name': partner_tenant.name,
            'total_earnings': total_earnings,
            'clients_referred': clients_referred,
            'active_clients': active_clients,
            'commission_rate': round(avg_commission_rate, 2),
            'last_payment': last_payment.paid_date if last_payment else None,
            'performance_score': round(performance_score, 2),
        })
    
    serializer = PartnerPerformanceSerializer(performance_data, many=True)
    return Response(serializer.data)
