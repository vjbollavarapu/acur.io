import logging
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from rest_framework.parsers import JSONParser
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.db.models import Count, Sum, Q
from django.http import JsonResponse
from datetime import datetime, timedelta

from admin_management.models import (
    SubscriptionPlan, TenantSubscription, UsageAnalytics, SystemLog,
    BillingTransaction, SystemMetrics, FeatureFlag, AdminAuditLog
)
from admin_management.serializers import (
    SubscriptionPlanSerializer, TenantSubscriptionSerializer, UsageAnalyticsSerializer,
    SystemLogSerializer, BillingTransactionSerializer, SystemMetricsSerializer,
    FeatureFlagSerializer, AdminAuditLogSerializer,
    CreateSubscriptionRequestSerializer, UpdateSubscriptionRequestSerializer,
    CancelSubscriptionRequestSerializer, UsageTrackingRequestSerializer,
    UsageSummaryResponseSerializer, SystemAnalyticsResponseSerializer,
    UsageLimitsResponseSerializer, UsageTrendsResponseSerializer,
    PaymentMethodSerializer, StripeWebhookSerializer,
    CreatePaymentIntentRequestSerializer, LogEntrySerializer,
    MetricsEntrySerializer, DashboardStatsSerializer
)
from admin_management.stripe_service import StripeService
from admin_management.usage_analytics_service import UsageAnalyticsService
from tenants.models import Tenant

User = get_user_model()
logger = logging.getLogger(__name__)

# Subscription Plans
class SubscriptionPlanListView(generics.ListCreateAPIView):
    """List and create subscription plans"""
    permission_classes = [IsAdminUser]
    serializer_class = SubscriptionPlanSerializer
    queryset = SubscriptionPlan.objects.filter(is_active=True).order_by('monthly_price')

class SubscriptionPlanDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a subscription plan"""
    permission_classes = [IsAdminUser]
    serializer_class = SubscriptionPlanSerializer
    queryset = SubscriptionPlan.objects.all()

# Tenant Subscriptions
class TenantSubscriptionListView(generics.ListAPIView):
    """List tenant subscriptions"""
    permission_classes = [IsAdminUser]
    serializer_class = TenantSubscriptionSerializer
    queryset = TenantSubscription.objects.all().order_by('-created_at')

class TenantSubscriptionDetailView(generics.RetrieveAPIView):
    """Retrieve tenant subscription details"""
    permission_classes = [IsAdminUser]
    serializer_class = TenantSubscriptionSerializer
    queryset = TenantSubscription.objects.all()

# Usage Analytics
class UsageAnalyticsListView(generics.ListAPIView):
    """List usage analytics"""
    permission_classes = [IsAdminUser]
    serializer_class = UsageAnalyticsSerializer
    queryset = UsageAnalytics.objects.all().order_by('-recorded_at')

# System Logs
class SystemLogListView(generics.ListAPIView):
    """List system logs"""
    permission_classes = [IsAdminUser]
    serializer_class = SystemLogSerializer
    queryset = SystemLog.objects.all().order_by('-timestamp')

# Billing Transactions
class BillingTransactionListView(generics.ListAPIView):
    """List billing transactions"""
    permission_classes = [IsAdminUser]
    serializer_class = BillingTransactionSerializer
    queryset = BillingTransaction.objects.all().order_by('-created_at')

# System Metrics
class SystemMetricsListView(generics.ListAPIView):
    """List system metrics"""
    permission_classes = [IsAdminUser]
    serializer_class = SystemMetricsSerializer
    queryset = SystemMetrics.objects.all().order_by('-recorded_at')

# Feature Flags
class FeatureFlagListView(generics.ListCreateAPIView):
    """List and create feature flags"""
    permission_classes = [IsAdminUser]
    serializer_class = FeatureFlagSerializer
    queryset = FeatureFlag.objects.all()

class FeatureFlagDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a feature flag"""
    permission_classes = [IsAdminUser]
    serializer_class = FeatureFlagSerializer
    queryset = FeatureFlag.objects.all()

# Admin Audit Logs
class AdminAuditLogListView(generics.ListAPIView):
    """List admin audit logs"""
    permission_classes = [IsAdminUser]
    serializer_class = AdminAuditLogSerializer
    queryset = AdminAuditLog.objects.all().order_by('-created_at')

# API Views
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_subscription(request):
    """Create a new subscription for tenant"""
    try:
        serializer = CreateSubscriptionRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        tenant = getattr(request.user, 'tenant', None)
        
        if not tenant:
            return Response(
                {'error': 'User not associated with a tenant'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get the plan
        try:
            plan = SubscriptionPlan.objects.get(id=data['plan_id'], is_active=True)
        except SubscriptionPlan.DoesNotExist:
            return Response(
                {'error': 'Subscription plan not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Create subscription using Stripe service
        stripe_service = StripeService()
        result = stripe_service.create_subscription(
            tenant=tenant,
            plan=plan,
            payment_method_id=data['payment_method_id'],
            billing_cycle=data['billing_cycle']
        )
        
        return Response(result, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        logger.error(f"Error creating subscription: {str(e)}")
        return Response(
            {'error': 'Failed to create subscription'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_subscription(request, subscription_id):
    """Update existing subscription"""
    try:
        serializer = UpdateSubscriptionRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        tenant = getattr(request.user, 'tenant', None)
        
        if not tenant or not hasattr(tenant, 'subscription'):
            return Response(
                {'error': 'No active subscription found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        tenant_subscription = tenant.subscription
        
        # Get the new plan
        try:
            new_plan = SubscriptionPlan.objects.get(id=data['plan_id'], is_active=True)
        except SubscriptionPlan.DoesNotExist:
            return Response(
                {'error': 'Subscription plan not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Update subscription using Stripe service
        stripe_service = StripeService()
        result = stripe_service.update_subscription(tenant_subscription, new_plan)
        
        return Response(result, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error updating subscription: {str(e)}")
        return Response(
            {'error': 'Failed to update subscription'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cancel_subscription(request, subscription_id):
    """Cancel subscription"""
    try:
        serializer = CancelSubscriptionRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        tenant = getattr(request.user, 'tenant', None)
        
        if not tenant or not hasattr(tenant, 'subscription'):
            return Response(
                {'error': 'No active subscription found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        tenant_subscription = tenant.subscription
        
        # Cancel subscription using Stripe service
        stripe_service = StripeService()
        result = stripe_service.cancel_subscription(
            tenant_subscription, 
            cancel_at_period_end=data['cancel_at_period_end']
        )
        
        return Response(result, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error canceling subscription: {str(e)}")
        return Response(
            {'error': 'Failed to cancel subscription'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def track_usage(request):
    """Track usage for analytics"""
    try:
        serializer = UsageTrackingRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        tenant = getattr(request.user, 'tenant', None)
        
        if not tenant:
            return Response(
                {'error': 'User not associated with a tenant'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Track usage using analytics service
        analytics_service = UsageAnalyticsService()
        success = analytics_service.track_usage(
            tenant=tenant,
            resource_type=data['resource_type'],
            count=data['count'],
            metadata=data['metadata']
        )
        
        if success:
            return Response({'message': 'Usage tracked successfully'}, status=status.HTTP_201_CREATED)
        else:
            return Response(
                {'error': 'Failed to track usage'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
    except Exception as e:
        logger.error(f"Error tracking usage: {str(e)}")
        return Response(
            {'error': 'Failed to track usage'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def usage_summary(request):
    """Get usage summary for tenant"""
    try:
        tenant = getattr(request.user, 'tenant', None)
        if not tenant:
            return Response(
                {'error': 'User not associated with a tenant'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        period_days = int(request.GET.get('period_days', 30))
        
        analytics_service = UsageAnalyticsService()
        summary = analytics_service.get_usage_summary(tenant, period_days)
        
        return Response(summary)
        
    except Exception as e:
        logger.error(f"Error getting usage summary: {str(e)}")
        return Response(
            {'error': 'Failed to get usage summary'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([IsAdminUser])
def system_analytics(request):
    """Get system-wide analytics"""
    try:
        period_days = int(request.GET.get('period_days', 30))
        
        analytics_service = UsageAnalyticsService()
        analytics = analytics_service.get_system_analytics(period_days)
        
        return Response(analytics)
        
    except Exception as e:
        logger.error(f"Error getting system analytics: {str(e)}")
        return Response(
            {'error': 'Failed to get system analytics'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def check_usage_limits(request):
    """Check usage limits for tenant"""
    try:
        tenant = getattr(request.user, 'tenant', None)
        if not tenant:
            return Response(
                {'error': 'User not associated with a tenant'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        resource_type = request.GET.get('resource_type')
        requested_count = int(request.GET.get('requested_count', 1))
        
        if not resource_type:
            return Response(
                {'error': 'resource_type parameter is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        analytics_service = UsageAnalyticsService()
        limits = analytics_service.check_usage_limits(tenant, resource_type, requested_count)
        
        return Response(limits)
        
    except Exception as e:
        logger.error(f"Error checking usage limits: {str(e)}")
        return Response(
            {'error': 'Failed to check usage limits'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def usage_trends(request):
    """Get usage trends for tenant"""
    try:
        tenant = getattr(request.user, 'tenant', None)
        if not tenant:
            return Response(
                {'error': 'User not associated with a tenant'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        resource_type = request.GET.get('resource_type')
        period_days = int(request.GET.get('period_days', 30))
        
        if not resource_type:
            return Response(
                {'error': 'resource_type parameter is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        analytics_service = UsageAnalyticsService()
        trends = analytics_service.get_usage_trends(tenant, resource_type, period_days)
        
        return Response({
            'resource_type': resource_type,
            'trends': trends,
            'period_days': period_days
        })
        
    except Exception as e:
        logger.error(f"Error getting usage trends: {str(e)}")
        return Response(
            {'error': 'Failed to get usage trends'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
def stripe_webhook(request):
    """Handle Stripe webhook events"""
    try:
        payload = request.body
        signature = request.META.get('HTTP_STRIPE_SIGNATURE')
        
        if not signature:
            return Response(
                {'error': 'Missing Stripe signature'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        stripe_service = StripeService()
        result = stripe_service.handle_webhook(payload, signature)
        
        return Response(result, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Stripe webhook error: {str(e)}")
        return Response(
            {'error': 'Webhook processing failed'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def payment_methods(request):
    """Get customer's payment methods"""
    try:
        tenant = getattr(request.user, 'tenant', None)
        if not tenant or not hasattr(tenant, 'subscription'):
            return Response(
                {'error': 'No active subscription found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        stripe_service = StripeService()
        payment_methods = stripe_service.get_customer_payment_methods(
            tenant.subscription.stripe_customer_id
        )
        
        return Response(payment_methods)
        
    except Exception as e:
        logger.error(f"Error getting payment methods: {str(e)}")
        return Response(
            {'error': 'Failed to get payment methods'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_payment_intent(request):
    """Create payment intent for one-time payments"""
    try:
        serializer = CreatePaymentIntentRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        tenant = getattr(request.user, 'tenant', None)
        
        stripe_service = StripeService()
        result = stripe_service.create_payment_intent(
            amount=data['amount'],
            currency=data['currency'],
            tenant=tenant
        )
        
        return Response(result, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        logger.error(f"Error creating payment intent: {str(e)}")
        return Response(
            {'error': 'Failed to create payment intent'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([IsAdminUser])
def create_log_entry(request):
    """Create a system log entry"""
    try:
        serializer = LogEntrySerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        tenant = getattr(request.user, 'tenant', None)
        
        log_entry = SystemLog.objects.create(
            level=data['level'],
            category=data['category'],
            message=data['message'],
            tenant=tenant,
            user=request.user,
            data=data['data'],
            request_id=data.get('request_id'),
            ip_address=request.META.get('REMOTE_ADDR'),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        
        return Response({'id': log_entry.id, 'message': 'Log entry created'}, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        logger.error(f"Error creating log entry: {str(e)}")
        return Response(
            {'error': 'Failed to create log entry'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([IsAdminUser])
def create_metrics_entry(request):
    """Create a system metrics entry"""
    try:
        serializer = MetricsEntrySerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        
        metrics_entry = SystemMetrics.objects.create(
            metric_type=data['metric_type'],
            value=data['value'],
            unit=data['unit'],
            metadata=data['metadata']
        )
        
        return Response({'id': metrics_entry.id, 'message': 'Metrics entry created'}, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        logger.error(f"Error creating metrics entry: {str(e)}")
        return Response(
            {'error': 'Failed to create metrics entry'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([IsAdminUser])
def dashboard_stats(request):
    """Get dashboard statistics for admin"""
    try:
        # Get basic counts
        total_tenants = Tenant.objects.count()
        active_subscriptions = TenantSubscription.objects.filter(status='active').count()
        
        # Get revenue data
        total_revenue = BillingTransaction.objects.filter(
            status='succeeded'
        ).aggregate(total=Sum('total_amount'))['total'] or 0
        
        # Monthly revenue (current month)
        current_month_start = timezone.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        monthly_revenue = BillingTransaction.objects.filter(
            status='succeeded',
            created_at__gte=current_month_start
        ).aggregate(total=Sum('total_amount'))['total'] or 0
        
        # Usage statistics
        total_transactions = UsageAnalytics.objects.filter(
            resource_type='transactions'
        ).aggregate(total=Sum('count'))['total'] or 0
        
        total_ai_runs = UsageAnalytics.objects.filter(
            resource_type='ai_runs'
        ).aggregate(total=Sum('count'))['total'] or 0
        
        total_reports = UsageAnalytics.objects.filter(
            resource_type='reports'
        ).aggregate(total=Sum('count'))['total'] or 0
        
        # System health metrics
        recent_metrics = SystemMetrics.objects.filter(
            recorded_at__gte=timezone.now() - timedelta(hours=1)
        )
        
        system_health_score = 95.0  # Default value
        active_users = 0
        error_rate = 0.0
        avg_response_time = 0.5
        
        if recent_metrics.exists():
            # Calculate system health based on recent metrics
            error_metrics = recent_metrics.filter(metric_type='error_rate')
            if error_metrics.exists():
                error_rate = error_metrics.first().value
                system_health_score = max(0, 100 - (error_rate * 100))
            
            response_time_metrics = recent_metrics.filter(metric_type='api_response_time')
            if response_time_metrics.exists():
                avg_response_time = response_time_metrics.first().value
            
            active_user_metrics = recent_metrics.filter(metric_type='active_users')
            if active_user_metrics.exists():
                active_users = int(active_user_metrics.first().value)
        
        stats = {
            'total_tenants': total_tenants,
            'active_subscriptions': active_subscriptions,
            'total_revenue': float(total_revenue),
            'monthly_revenue': float(monthly_revenue),
            'total_transactions': total_transactions,
            'total_ai_runs': total_ai_runs,
            'total_reports': total_reports,
            'system_health_score': system_health_score,
            'active_users': active_users,
            'error_rate': error_rate,
            'avg_response_time': avg_response_time
        }
        
        serializer = DashboardStatsSerializer(stats)
        return Response(serializer.data)
        
    except Exception as e:
        logger.error(f"Error getting dashboard stats: {str(e)}")
        return Response(
            {'error': 'Failed to get dashboard statistics'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([IsAdminUser])
def tenant_analytics(request, tenant_id):
    """Get comprehensive analytics for a specific tenant"""
    try:
        tenant = Tenant.objects.get(id=tenant_id)
        
        analytics_service = UsageAnalyticsService()
        analytics = analytics_service.get_tenant_analytics(tenant)
        
        return Response(analytics)
        
    except Tenant.DoesNotExist:
        return Response(
            {'error': 'Tenant not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        logger.error(f"Error getting tenant analytics: {str(e)}")
        return Response(
            {'error': 'Failed to get tenant analytics'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
