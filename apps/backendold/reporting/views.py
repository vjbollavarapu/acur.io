import logging
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.parsers import JSONParser
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.db.models import Count, Q, Avg
from django.http import HttpResponse
from datetime import datetime, timedelta

from .models import (
    ReportTemplate, ScheduledReport, GeneratedReport, 
    ReportExport, AIReportMetrics, ReportSubscription, ReportDeliveryLog
)
from .serializers import (
    ReportTemplateSerializer, ReportTemplateCreateSerializer,
    ScheduledReportSerializer, ScheduledReportCreateSerializer, ScheduledReportUpdateSerializer,
    GeneratedReportSerializer, GeneratedReportCreateSerializer,
    ReportExportSerializer, ReportSubscriptionSerializer, ReportDeliveryLogSerializer,
    ReportGenerationRequestSerializer, ReportExportRequestSerializer,
    ReportDashboardStatsSerializer, AIInsightsSerializer
)
from .ai_report_generator import AIReportGenerator
from .report_export_service import ReportExportService
from .tasks import generate_on_demand_report, process_scheduled_reports
from tenants.models import Tenant

User = get_user_model()
logger = logging.getLogger(__name__)

# Report Templates
class ReportTemplateListView(generics.ListCreateAPIView):
    """List and create report templates"""
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ReportTemplateCreateSerializer
        return ReportTemplateSerializer
    
    def get_queryset(self):
        return ReportTemplate.objects.filter(
            Q(created_by=self.request.user) | Q(is_active=True)
        ).order_by('-created_at')
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class ReportTemplateDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a report template"""
    permission_classes = [IsAuthenticated]
    serializer_class = ReportTemplateSerializer
    
    def get_queryset(self):
        return ReportTemplate.objects.filter(
            Q(created_by=self.request.user) | Q(is_active=True)
        )

# Scheduled Reports
class ScheduledReportListView(generics.ListCreateAPIView):
    """List and create scheduled reports"""
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return ScheduledReportCreateSerializer
        return ScheduledReportSerializer
    
    def get_queryset(self):
        return ScheduledReport.objects.filter(
            created_by=self.request.user
        ).order_by('-created_at')
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class ScheduledReportDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a scheduled report"""
    permission_classes = [IsAuthenticated]
    serializer_class = ScheduledReportUpdateSerializer
    
    def get_queryset(self):
        return ScheduledReport.objects.filter(created_by=self.request.user)

# Generated Reports
class GeneratedReportListView(generics.ListAPIView):
    """List generated reports"""
    permission_classes = [IsAuthenticated]
    serializer_class = GeneratedReportSerializer
    
    def get_queryset(self):
        return GeneratedReport.objects.filter(
            generated_by=self.request.user
        ).order_by('-generated_at')

class GeneratedReportDetailView(generics.RetrieveAPIView):
    """Retrieve a generated report"""
    permission_classes = [IsAuthenticated]
    serializer_class = GeneratedReportSerializer
    
    def get_queryset(self):
        return GeneratedReport.objects.filter(generated_by=self.request.user)

# Report Exports
class ReportExportListView(generics.ListAPIView):
    """List report exports"""
    permission_classes = [IsAuthenticated]
    serializer_class = ReportExportSerializer
    
    def get_queryset(self):
        return ReportExport.objects.filter(
            exported_by=self.request.user
        ).order_by('-exported_at')

# API Views
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_report(request):
    """Generate an on-demand report"""
    try:
        serializer = ReportGenerationRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        tenant = getattr(request.user, 'tenant', None)
        
        if not tenant:
            return Response(
                {'error': 'User not associated with a tenant'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Queue the report generation task
        task = generate_on_demand_report.delay(
            tenant.id,
            request.user.id,
            data['report_type'],
            data['period_start'].isoformat(),
            data['period_end'].isoformat(),
            data.get('template_id')
        )
        
        return Response({
            'message': 'Report generation started',
            'task_id': task.id,
            'report_type': data['report_type'],
            'period_start': data['period_start'],
            'period_end': data['period_end']
        }, status=status.HTTP_202_ACCEPTED)
        
    except Exception as e:
        logger.error(f"Error generating report: {str(e)}")
        return Response(
            {'error': 'Failed to generate report'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def export_report(request):
    """Export a report to various formats"""
    try:
        serializer = ReportExportRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        
        # Get the generated report
        try:
            generated_report = GeneratedReport.objects.get(
                id=data['report_id'],
                generated_by=request.user
            )
        except GeneratedReport.DoesNotExist:
            return Response(
                {'error': 'Report not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Export the report
        export_service = ReportExportService()
        
        if data['export_format'] == 'pdf':
            filepath = export_service.export_to_pdf(generated_report)
        elif data['export_format'] == 'excel':
            filepath = export_service.export_to_excel(generated_report)
        elif data['export_format'] == 'json':
            filepath = export_service.export_to_json(generated_report)
        elif data['export_format'] == 'csv':
            filepath = export_service.export_to_csv(generated_report)
        else:
            return Response(
                {'error': 'Invalid export format'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get the export record
        export_record = ReportExport.objects.filter(
            generated_report=generated_report,
            export_format=data['export_format']
        ).order_by('-exported_at').first()
        
        if export_record:
            return Response({
                'message': 'Report exported successfully',
                'export_id': export_record.id,
                'file_path': filepath,
                'export_format': data['export_format']
            })
        else:
            return Response(
                {'error': 'Export record not found'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
    except Exception as e:
        logger.error(f"Error exporting report: {str(e)}")
        return Response(
            {'error': 'Failed to export report'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def download_export(request, export_id):
    """Download an exported report"""
    try:
        export_record = ReportExport.objects.get(
            id=export_id,
            exported_by=request.user
        )
        
        export_service = ReportExportService()
        response = export_service.get_export_response(export_record)
        
        return response
        
    except ReportExport.DoesNotExist:
        return Response(
            {'error': 'Export not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        logger.error(f"Error downloading export: {str(e)}")
        return Response(
            {'error': 'Failed to download export'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_stats(request):
    """Get reporting dashboard statistics"""
    try:
        user = request.user
        
        # Get basic counts
        total_reports = GeneratedReport.objects.filter(generated_by=user).count()
        scheduled_reports = ScheduledReport.objects.filter(created_by=user).count()
        completed_reports = GeneratedReport.objects.filter(
            generated_by=user, status='completed'
        ).count()
        failed_reports = GeneratedReport.objects.filter(
            generated_by=user, status='failed'
        ).count()
        pending_reports = GeneratedReport.objects.filter(
            generated_by=user, status='generating'
        ).count()
        total_exports = ReportExport.objects.filter(exported_by=user).count()
        
        # Calculate average generation time
        completed_reports_with_duration = GeneratedReport.objects.filter(
            generated_by=user, 
            status='completed',
            completed_at__isnull=False
        ).exclude(completed_at__isnull=True)
        
        avg_generation_time = None
        if completed_reports_with_duration.exists():
            total_duration = timedelta()
            count = 0
            for report in completed_reports_with_duration:
                duration = report.duration
                if duration:
                    total_duration += duration
                    count += 1
            
            if count > 0:
                avg_generation_time = total_duration / count
        
        # Get last report date
        last_report = GeneratedReport.objects.filter(
            generated_by=user
        ).order_by('-generated_at').first()
        last_report_date = last_report.generated_at if last_report else None
        
        # Get next scheduled report
        next_scheduled = ScheduledReport.objects.filter(
            created_by=user,
            is_active=True,
            status='active'
        ).order_by('next_run_at').first()
        next_scheduled_report = next_scheduled.next_run_at if next_scheduled else None
        
        stats = {
            'total_reports': total_reports,
            'scheduled_reports': scheduled_reports,
            'completed_reports': completed_reports,
            'failed_reports': failed_reports,
            'pending_reports': pending_reports,
            'total_exports': total_exports,
            'avg_generation_time': avg_generation_time,
            'last_report_date': last_report_date,
            'next_scheduled_report': next_scheduled_report
        }
        
        serializer = ReportDashboardStatsSerializer(stats)
        return Response(serializer.data)
        
    except Exception as e:
        logger.error(f"Error getting dashboard stats: {str(e)}")
        return Response(
            {'error': 'Failed to get dashboard statistics'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def ai_insights(request, report_id):
    """Get AI insights for a specific report"""
    try:
        generated_report = GeneratedReport.objects.get(
            id=report_id,
            generated_by=request.user
        )
        
        # Get AI metrics if available
        if hasattr(generated_report, 'ai_metrics'):
            ai_metrics = generated_report.ai_metrics
            insights_data = {
                'overall_health_score': ai_metrics.overall_health_score,
                'tax_health_score': ai_metrics.tax_health_score,
                'reconciliation_completeness': ai_metrics.reconciliation_completeness_percentage,
                'compliance_risk_score': ai_metrics.compliance_risk_score,
                'total_anomalies': ai_metrics.compliance_anomalies_count,
                'total_recommendations': (
                    len(ai_metrics.tax_health_recommendations or []) +
                    len(ai_metrics.compliance_recommendations or []) +
                    len(ai_metrics.improvement_suggestions or [])
                ),
                'ai_insights': ai_metrics.ai_insights or [],
                'risk_factors': ai_metrics.risk_factors or [],
                'improvement_suggestions': ai_metrics.improvement_suggestions or []
            }
        else:
            # Fallback to report data
            report_data = generated_report.report_data
            insights_data = {
                'overall_health_score': report_data.get('summary', {}).get('overall_health_score', 0),
                'tax_health_score': report_data.get('summary', {}).get('tax_health_score', 0),
                'reconciliation_completeness': report_data.get('summary', {}).get('reconciliation_completeness', 0),
                'compliance_risk_score': report_data.get('summary', {}).get('compliance_risk_score', 0),
                'total_anomalies': report_data.get('summary', {}).get('total_anomalies', 0),
                'total_recommendations': report_data.get('summary', {}).get('total_recommendations', 0),
                'ai_insights': report_data.get('overall_analysis', {}).get('ai_insights', []),
                'risk_factors': report_data.get('overall_analysis', {}).get('risk_factors', []),
                'improvement_suggestions': report_data.get('overall_analysis', {}).get('improvement_suggestions', [])
            }
        
        serializer = AIInsightsSerializer(insights_data)
        return Response(serializer.data)
        
    except GeneratedReport.DoesNotExist:
        return Response(
            {'error': 'Report not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        logger.error(f"Error getting AI insights: {str(e)}")
        return Response(
            {'error': 'Failed to get AI insights'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def subscribe_to_report(request, scheduled_report_id):
    """Subscribe to a scheduled report"""
    try:
        scheduled_report = ScheduledReport.objects.get(
            id=scheduled_report_id,
            is_active=True
        )
        
        subscription, created = ReportSubscription.objects.get_or_create(
            user=request.user,
            scheduled_report=scheduled_report,
            defaults={'is_active': True}
        )
        
        if not created:
            subscription.is_active = True
            subscription.unsubscribed_at = None
            subscription.save()
        
        return Response({
            'message': 'Successfully subscribed to report',
            'subscription_id': subscription.id
        })
        
    except ScheduledReport.DoesNotExist:
        return Response(
            {'error': 'Scheduled report not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        logger.error(f"Error subscribing to report: {str(e)}")
        return Response(
            {'error': 'Failed to subscribe to report'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def unsubscribe_from_report(request, scheduled_report_id):
    """Unsubscribe from a scheduled report"""
    try:
        subscription = ReportSubscription.objects.get(
            user=request.user,
            scheduled_report_id=scheduled_report_id
        )
        
        subscription.is_active = False
        subscription.unsubscribed_at = timezone.now()
        subscription.save()
        
        return Response({
            'message': 'Successfully unsubscribed from report'
        })
        
    except ReportSubscription.DoesNotExist:
        return Response(
            {'error': 'Subscription not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        logger.error(f"Error unsubscribing from report: {str(e)}")
        return Response(
            {'error': 'Failed to unsubscribe from report'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_subscriptions(request):
    """Get user's report subscriptions"""
    try:
        subscriptions = ReportSubscription.objects.filter(
            user=request.user,
            is_active=True
        ).order_by('-subscribed_at')
        
        serializer = ReportSubscriptionSerializer(subscriptions, many=True)
        return Response(serializer.data)
        
    except Exception as e:
        logger.error(f"Error getting subscriptions: {str(e)}")
        return Response(
            {'error': 'Failed to get subscriptions'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def process_scheduled_reports_task(request):
    """Manually trigger scheduled reports processing (admin only)"""
    try:
        # Check if user is admin (you might want to add proper admin permission check)
        if not request.user.is_staff:
            return Response(
                {'error': 'Admin permission required'}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Queue the task
        task = process_scheduled_reports.delay()
        
        return Response({
            'message': 'Scheduled reports processing started',
            'task_id': task.id
        })
        
    except Exception as e:
        logger.error(f"Error processing scheduled reports: {str(e)}")
        return Response(
            {'error': 'Failed to process scheduled reports'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )