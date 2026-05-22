"""
Advisory views for AI-driven insights management.

Provides aggregation endpoint and insights management with tenant isolation.
"""

from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.throttling import UserRateThrottle
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Sum, Avg, Count
from django.utils import timezone
from django.http import HttpResponse
from datetime import datetime, timedelta
from decimal import Decimal
import requests
import logging
import csv

from core.views import TenantFilteredViewSet
from core.decorators import feature_flag_required_class, feature_flag_required
from .models import AdvisoryInsight, Feedback, AdvisoryRetrainLog
from .serializers import AdvisoryInsightSerializer, FeedbackSerializer, FeedbackCreateSerializer, AdvisoryRetrainLogSerializer

logger = logging.getLogger(__name__)


class AdvisoryRefreshView(APIView):
    """
    Advisory refresh endpoint.
    
    Collects latest data from all modules and generates AI recommendations.
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """Refresh advisory insights with latest data."""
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
            
            # Collect latest data from all modules
            aggregated_data = self._collect_financial_data(tenant_id)
            
            # Map data to AI Engine expected format
            ai_payload = {
                "reconciliation": {
                    "match_rate": aggregated_data.get("reconciliation", {}).get("match_rate", 0),
                    "unmatched_bank": aggregated_data.get("reconciliation", {}).get("unmatched_bank", 0),
                    "unmatched_invoices": aggregated_data.get("reconciliation", {}).get("total_invoices", 0) - aggregated_data.get("reconciliation", {}).get("matches_found", 0)
                },
                "compliance": {
                    "estimated_gst": aggregated_data.get("compliance", {}).get("estimated_gst", 0),
                    "imbalance_flag": aggregated_data.get("compliance", {}).get("has_anomalies", False)
                },
                "forecast": {
                    "history": aggregated_data.get("forecast", {}).get("historical_liabilities", []),
                    "next_month": aggregated_data.get("forecast", {}).get("next_month_prediction", 0)
                },
                "financial_kpis": {
                    "cash_in": aggregated_data.get("financial_kpis", {}).get("cash_in", 0),
                    "cash_out": aggregated_data.get("financial_kpis", {}).get("cash_out", 0)
                }
            }
            
            # Send to AI Engine for recommendations
            ai_recommendations = self._get_ai_recommendations(ai_payload)
            
            # Save recommendations as AdvisoryInsight objects
            saved_insights = self._save_insights(ai_recommendations, tenant_id, request.user)
            
            return Response({
                "status": "success",
                "message": f"Generated {len(saved_insights)} advisory insights",
                "insights": AdvisoryInsightSerializer(saved_insights, many=True).data,
                "data_summary": {
                    "reconciliation": aggregated_data.get("reconciliation", {}),
                    "compliance": aggregated_data.get("compliance", {}),
                    "forecast": aggregated_data.get("forecast", {}),
                    "financial_kpis": aggregated_data.get("financial_kpis", {})
                }
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            logger.error(f"Advisory refresh failed: {str(e)}")
            return Response(
                {"error": f"Advisory refresh failed: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def _collect_financial_data(self, tenant_id):
        """Collect latest data from all financial modules."""
        aggregated_data = {}
        
        try:
            # Reconciliation data
            from reconciliation.models import ReconciliationRun
            latest_reconciliation = ReconciliationRun.objects.filter(
                tenant_id=tenant_id
            ).order_by('-run_date').first()
            
            if latest_reconciliation:
                aggregated_data['reconciliation'] = {
                    'last_run_date': latest_reconciliation.run_date.isoformat(),
                    'match_rate': float(latest_reconciliation.match_rate),
                    'total_bank_transactions': latest_reconciliation.total_bank_transactions,
                    'total_invoices': latest_reconciliation.total_invoices,
                    'total_bills': latest_reconciliation.total_bills,
                    'matches_found': latest_reconciliation.matches_found,
                    'unmatched_bank': latest_reconciliation.total_bank_transactions - latest_reconciliation.matches_found
                }
            else:
                aggregated_data['reconciliation'] = {
                    'last_run_date': None,
                    'match_rate': 0.0,
                    'total_bank_transactions': 0,
                    'total_invoices': 0,
                    'total_bills': 0,
                    'matches_found': 0,
                    'unmatched_bank': 0
                }
                
        except Exception as e:
            logger.warning(f"Failed to collect reconciliation data: {e}")
            aggregated_data['reconciliation'] = {}
        
        try:
            # Compliance data
            from compliance.models import ComplianceResult
            latest_compliance = ComplianceResult.objects.filter(
                tenant_id=tenant_id,
                analysis_type='scheduled_tax_compliance'
            ).order_by('-report_date').first()
            
            if latest_compliance:
                aggregated_data['compliance'] = {
                    'report_date': latest_compliance.report_date.isoformat(),
                    'estimated_gst': float(latest_compliance.get_estimated_gst()),
                    'confidence_score': latest_compliance.confidence_score,
                    'has_anomalies': latest_compliance.has_anomalies(),
                    'summary_metrics': latest_compliance.get_summary_metrics()
                }
            else:
                aggregated_data['compliance'] = {
                    'report_date': None,
                    'estimated_gst': 0.0,
                    'confidence_score': 0.0,
                    'has_anomalies': False,
                    'summary_metrics': {}
                }
                
        except Exception as e:
            logger.warning(f"Failed to collect compliance data: {e}")
            aggregated_data['compliance'] = {}
        
        try:
            # Forecast data
            from compliance.models import ForecastResult
            latest_forecast = ForecastResult.objects.filter(
                tenant_id=tenant_id
            ).order_by('-report_date').first()
            
            if latest_forecast:
                # Get last 6 months of liabilities
                six_months_ago = timezone.now().date() - timedelta(days=180)
                from compliance.models import ComplianceResult
                historical_liabilities = []
                
                compliance_results = ComplianceResult.objects.filter(
                    tenant_id=tenant_id,
                    report_date__gte=six_months_ago,
                    analysis_type='scheduled_tax_compliance'
                ).order_by('report_date')
                
                for result in compliance_results:
                    gst_amount = result.get_estimated_gst()
                    if gst_amount > 0:
                        historical_liabilities.append(float(gst_amount))
                
                aggregated_data['forecast'] = {
                    'next_month_prediction': float(latest_forecast.forecast_amount),
                    'ma3': float(latest_forecast.ma3),
                    'ma6': float(latest_forecast.ma6),
                    'confidence_score': latest_forecast.confidence_score,
                    'historical_liabilities': historical_liabilities,
                    'reasoning': latest_forecast.reasoning
                }
            else:
                aggregated_data['forecast'] = {
                    'next_month_prediction': 0.0,
                    'ma3': 0.0,
                    'ma6': 0.0,
                    'confidence_score': 0.0,
                    'historical_liabilities': [],
                    'reasoning': 'No forecast data available'
                }
                
        except Exception as e:
            logger.warning(f"Failed to collect forecast data: {e}")
            aggregated_data['forecast'] = {}
        
        try:
            # Financial KPIs - Cash in/out for last 30 days
            from reconciliation.models import Invoice, Bill
            thirty_days_ago = timezone.now().date() - timedelta(days=30)
            
            # Cash in (invoices paid)
            cash_in = Invoice.objects.filter(
                tenant_id=tenant_id,
                created_at__gte=thirty_days_ago
            ).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
            
            # Cash out (bills paid)
            cash_out = Bill.objects.filter(
                tenant_id=tenant_id,
                created_at__gte=thirty_days_ago
            ).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')
            
            aggregated_data['financial_kpis'] = {
                'cash_in': float(cash_in),
                'cash_out': float(cash_out),
                'net_cash_flow': float(cash_in - cash_out),
                'period_days': 30
            }
            
        except Exception as e:
            logger.warning(f"Failed to collect financial KPIs: {e}")
            aggregated_data['financial_kpis'] = {
                'cash_in': 0.0,
                'cash_out': 0.0,
                'net_cash_flow': 0.0,
                'period_days': 30
            }
        
        return aggregated_data
    
    def _get_ai_recommendations(self, data):
        """Send data to AI Engine and get recommendations."""
        try:
            from django.conf import settings
            ai_engine_url = getattr(settings, 'AI_ENGINE_URL', 'http://localhost:8001')
            
            response = requests.post(
                f"{ai_engine_url}/advisory/recommend",
                json=data,
                timeout=30
            )
            response.raise_for_status()
            ai_result = response.json()
            
            # Extract recommendations from AI response
            if 'insights' in ai_result:
                return ai_result['insights']
            elif 'recommendations' in ai_result:
                return ai_result['recommendations']
            else:
                logger.warning("AI Engine response missing 'insights' or 'recommendations' key")
                return self._get_mock_recommendations(data)
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to connect to AI engine: {e}")
            # Return mock recommendations if AI engine is unavailable
            return self._get_mock_recommendations(data)
        except Exception as e:
            logger.error(f"AI engine request failed: {e}")
            return self._get_mock_recommendations(data)
    
    def _get_mock_recommendations(self, data):
        """Generate mock recommendations when AI engine is unavailable."""
        recommendations = []
        
        # Reconciliation recommendations
        reconciliation = data.get('reconciliation', {})
        if reconciliation.get('match_rate', 0) < 0.8:
            recommendations.append({
                'category': 'CASHFLOW',
                'title': 'Low Reconciliation Match Rate',
                'recommendation': f"Your reconciliation match rate is {reconciliation.get('match_rate', 0):.1%}. Consider reviewing unmatched transactions to improve accuracy.",
                'confidence': 0.85,
                'impact': 'HIGH',
                'meta': {
                    'source': 'reconciliation',
                    'match_rate': reconciliation.get('match_rate', 0),
                    'unmatched_count': reconciliation.get('unmatched_bank', 0)
                }
            })
        
        # Compliance recommendations
        compliance = data.get('compliance', {})
        if compliance.get('has_anomalies', False):
            recommendations.append({
                'category': 'COMPLIANCE',
                'title': 'Tax Compliance Anomalies Detected',
                'recommendation': "Anomalies detected in your tax compliance data. Review the flagged items for potential issues.",
                'confidence': 0.9,
                'impact': 'HIGH',
                'meta': {
                    'source': 'compliance',
                    'estimated_gst': compliance.get('estimated_gst', 0),
                    'confidence_score': compliance.get('confidence_score', 0)
                }
            })
        
        # Cash flow recommendations
        kpis = data.get('financial_kpis', {})
        net_cash_flow = kpis.get('net_cash_flow', 0)
        if net_cash_flow < 0:
            recommendations.append({
                'category': 'CASHFLOW',
                'title': 'Negative Cash Flow Alert',
                'recommendation': f"Your net cash flow is negative (${abs(net_cash_flow):,.2f}). Consider reviewing expenses or increasing revenue.",
                'confidence': 0.95,
                'impact': 'HIGH',
                'meta': {
                    'source': 'financial_kpis',
                    'cash_in': kpis.get('cash_in', 0),
                    'cash_out': kpis.get('cash_out', 0),
                    'net_cash_flow': net_cash_flow
                }
            })
        
        # Forecast recommendations
        forecast = data.get('forecast', {})
        if forecast.get('confidence_score', 0) > 0.7:
            next_month = forecast.get('next_month_prediction', 0)
            if next_month > 0:
                recommendations.append({
                    'category': 'CASHFLOW',
                    'title': 'Upcoming Tax Liability Forecast',
                    'recommendation': f"Based on historical data, your next month's tax liability is forecasted at ${next_month:,.2f}. Plan accordingly.",
                    'confidence': forecast.get('confidence_score', 0),
                    'impact': 'MEDIUM',
                    'meta': {
                        'source': 'forecast',
                        'next_month_prediction': next_month,
                        'ma3': forecast.get('ma3', 0),
                        'ma6': forecast.get('ma6', 0)
                    }
                })
        
        return recommendations
    
    def _save_insights(self, recommendations, tenant_id, user):
        """Save AI recommendations as AdvisoryInsight objects."""
        saved_insights = []
        
        for rec in recommendations:
            insight = AdvisoryInsight.objects.create(
                tenant_id=tenant_id,
                category=rec['category'],
                title=rec['title'],
                recommendation=rec['recommendation'],
                confidence=rec['confidence'],
                impact=rec['impact'],
                meta=rec.get('meta', {}),
                created_by=user
            )
            saved_insights.append(insight)
            
            # Send notification to tenant admins for high-impact insights
            if insight.impact == 'HIGH':
                self._notify_tenant_admins(insight, tenant_id)
        
        return saved_insights
    
    def _notify_tenant_admins(self, insight, tenant_id):
        """Send notifications to tenant admins for high-impact insights."""
        try:
            from accounts.models import User
            from notifications.tasks import send_advisory_alert
            
            # Get tenant admin users
            admin_users = User.objects.filter(
                memberships__tenant_id=tenant_id,
                memberships__is_active=True,
                is_staff=True
            ).distinct()
            
            # Send notifications to each admin
            for admin_user in admin_users:
                send_advisory_alert.delay(
                    user_id=admin_user.id,
                    tenant_id=tenant_id,
                    insight_id=insight.id
                )
                
            logger.info(f"Queued advisory alerts for {admin_users.count()} admins for insight {insight.id}")
            
        except Exception as e:
            logger.error(f"Failed to send advisory notifications: {str(e)}")


class AdvisoryInsightViewSet(TenantFilteredViewSet):
    """
    ViewSet for advisory insight management with tenant filtering.
    
    Provides CRUD operations for AdvisoryInsight with tenant isolation.
    """
    
    queryset = AdvisoryInsight.objects.all()
    serializer_class = AdvisoryInsightSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'recommendation']
    filterset_fields = ['category', 'impact', 'confidence']
    ordering_fields = ['created_at', 'confidence', 'impact']
    ordering = ['-created_at']
    
    def perform_create(self, serializer):
        """Create advisory insight with tenant context."""
        serializer.save(
            tenant_id=self.request.tenant_id,
            created_by=self.request.user
        )
    
    @action(detail=False, methods=['get'])
    def high_impact(self, request):
        """Get high impact insights."""
        queryset = self.get_queryset().filter(impact='HIGH')
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_category(self, request):
        """Get insights grouped by category."""
        category = request.query_params.get('category')
        if category:
            queryset = self.get_queryset().filter(category=category)
        else:
            queryset = self.get_queryset()
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get advisory insight statistics."""
        queryset = self.get_queryset()
        
        stats = {
            'total_insights': queryset.count(),
            'high_impact_insights': queryset.filter(impact='HIGH').count(),
            'medium_impact_insights': queryset.filter(impact='MEDIUM').count(),
            'low_impact_insights': queryset.filter(impact='LOW').count(),
            'average_confidence': queryset.aggregate(avg=Avg('confidence'))['avg'] or 0.0,
            'by_category': {},
            'by_impact': {}
        }
        
        # Category breakdown
        for category, _ in AdvisoryInsight.CATEGORY_CHOICES:
            stats['by_category'][category] = queryset.filter(category=category).count()
        
        # Impact breakdown
        for impact, _ in AdvisoryInsight.IMPACT_CHOICES:
            stats['by_impact'][impact] = queryset.filter(impact=impact).count()
        
        return Response(stats)
    

@feature_flag_required_class('EXPORTS')
class AdvisoryExportView(APIView):
    """
    Export endpoint for advisory insights.
    
    Supports both CSV and PDF export formats.
    GET /api/v1/advisory/export.csv?days=90
    GET /api/v1/advisory/export.pdf?days=90
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request, *args, **kwargs):
        try:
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
            days = int(request.query_params.get('days', 90))
            
            from reports.exporters import advisory_to_csv, advisory_to_pdf
            
            if request.path.endswith('.csv'):
                return advisory_to_csv(tenant_id, days)
            elif request.path.endswith('.pdf'):
                return advisory_to_pdf(tenant_id, days)
            else:
                return Response(
                    {"error": "Invalid export format. Use .csv or .pdf"},
                    status=status.HTTP_400_BAD_REQUEST
                )
        except Exception as e:
            logger.error(f"Error exporting advisory insights: {e}", exc_info=True)
            return Response(
                {"error": f"Export failed: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@feature_flag_required_class('LEARNING_LOOP')
class FeedbackView(APIView):
    """
    Feedback endpoint for user feedback on advisory insights.
    
    POST /api/v1/advisory/feedback/
    """
    permission_classes = [IsAuthenticated]
    throttle_classes = [UserRateThrottle]
    throttle_scope = 'feedback'
    
    def post(self, request):
        """
        Submit feedback for an advisory insight.
        
        Body: {
            "insight_id": "uuid",
            "helpful": true/false,
            "notes": "optional string"
        }
        """
        try:
            # Validate input
            serializer = FeedbackCreateSerializer(data=request.data, context={'request': request})
            serializer.is_valid(raise_exception=True)
            
            # Get the insight
            insight_id = serializer.validated_data['insight']
            try:
                insight = AdvisoryInsight.objects.get(
                    id=insight_id,
                    tenant_id=request.tenant_id
                )
            except AdvisoryInsight.DoesNotExist:
                return Response(
                    {"error": "Insight not found"},
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Create or update feedback
            feedback, created = Feedback.objects.update_or_create(
                insight=insight,
                acted_by=request.user,
                tenant_id=request.tenant_id,
                defaults={
                    'helpful': serializer.validated_data['helpful'],
                    'notes': serializer.validated_data.get('notes', '')
                }
            )
            
            # Send feedback to AI Engine for learning
            self._send_feedback_to_ai_engine(request, insight, feedback)
            
            return Response(
                FeedbackSerializer(feedback).data,
                status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
            )
            
        except Exception as e:
            logger.error(f"Error submitting feedback: {e}", exc_info=True)
            return Response(
                {"error": f"Failed to submit feedback: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def _send_feedback_to_ai_engine(self, request, insight, feedback):
        """
        Send feedback to AI Engine for learning.
        """
        try:
            # Get latest financial signals
            signals = self._get_financial_signals(request.tenant_id)
            
            # Prepare payload for AI Engine
            payload = {
                "tenant_id": str(request.tenant_id),
                "insight_id": str(insight.id),
                "helpful": feedback.helpful,
                "notes": feedback.notes or "",
                "signals": signals,
                "timestamp": timezone.now().isoformat()
            }
            
            # Send to AI Engine
            ai_engine_url = "http://localhost:8001/feedback/learn"
            response = requests.post(
                ai_engine_url,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                logger.info(f"Feedback sent to AI Engine successfully for insight {insight.id}")
            else:
                logger.warning(f"AI Engine returned status {response.status_code}: {response.text}")
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to send feedback to AI Engine: {e}")
        except Exception as e:
            logger.error(f"Error sending feedback to AI Engine: {e}")
    
    def _get_financial_signals(self, tenant_id):
        """
        Get latest financial signals for the tenant.
        """
        try:
            # Get latest reconciliation data
            from reconciliation.models import ReconciliationRun
            latest_reconciliation = ReconciliationRun.objects.filter(
                tenant_id=tenant_id
            ).order_by('-created_at').first()
            
            match_rate = 0.0
            if latest_reconciliation and latest_reconciliation.match_summary:
                match_rate = latest_reconciliation.match_summary.get('match_rate', 0.0)
            
            # Get latest compliance data
            from compliance.models import ComplianceResult
            latest_compliance = ComplianceResult.objects.filter(
                tenant_id=tenant_id
            ).order_by('-created_at').first()
            
            estimated_gst = 0.0
            if latest_compliance and latest_compliance.summary:
                estimated_gst = latest_compliance.summary.get('estimated_gst_payable', 0.0)
            
            # Calculate net cash (simplified)
            from reconciliation.models import Invoice, Bill
            from django.db.models import Sum
            
            cash_in = Invoice.objects.filter(
                tenant_id=tenant_id,
                status='paid',
                issue_date__gte=timezone.now() - timedelta(days=30)
            ).aggregate(total=Sum('amount'))['total'] or 0
            
            cash_out = Bill.objects.filter(
                tenant_id=tenant_id,
                status='paid',
                due_date__gte=timezone.now() - timedelta(days=30)
            ).aggregate(total=Sum('amount'))['total'] or 0
            
            net_cash = float(cash_in - cash_out)
            
            return {
                "match_rate": float(match_rate),
                "estimated_gst": float(estimated_gst),
                "net_cash": net_cash
            }
            
        except Exception as e:
            logger.error(f"Error getting financial signals: {e}")
            return {
                "match_rate": 0.0,
                "estimated_gst": 0.0,
                "net_cash": 0.0
            }


@feature_flag_required_class('LEARNING_LOOP')
class RetrainView(APIView):
    """
    Retrain endpoint for AI model retraining.
    
    POST /api/v1/advisory/retrain/
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        """
        Trigger AI model retraining.
        """
        try:
            # Create retrain log entry
            retrain_log = AdvisoryRetrainLog.objects.create(
            tenant_id=request.tenant_id,
                retrain_type=request.data.get('type', 'manual'),
                status='started'
            )
            
            # Get feedback count and helpful ratio
            feedback_count = Feedback.objects.filter(tenant_id=request.tenant_id).count()
            helpful_count = Feedback.objects.filter(tenant_id=request.tenant_id, helpful=True).count()
            helpful_ratio = helpful_count / feedback_count if feedback_count > 0 else 0.0
            
            retrain_log.feedback_count = feedback_count
            retrain_log.helpful_ratio = helpful_ratio
            retrain_log.save()
            
            # Send retrain request to AI Engine
            ai_engine_url = "http://localhost:8001/models/retrain"
            payload = {
                "tenant_id": str(request.tenant_id),
                "feedback_count": feedback_count,
                "helpful_ratio": helpful_ratio
            }
            
            response = requests.post(
                ai_engine_url,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                retrain_log.status = 'completed'
                retrain_log.parameters_updated = result.get('parameters_updated', {})
                retrain_log.new_helpful_ratio = result.get('new_helpful_ratio')
                retrain_log.completed_at = timezone.now()
                retrain_log.save()
                
                return Response({
                    "message": "Model retrained successfully",
                    "retrain_log_id": str(retrain_log.id),
                    "feedback_count": feedback_count,
                    "helpful_ratio": helpful_ratio
                })
            else:
                retrain_log.status = 'failed'
                retrain_log.error_message = f"AI Engine returned status {response.status_code}: {response.text}"
                retrain_log.completed_at = timezone.now()
                retrain_log.save()
                
                return Response(
                    {"error": "Retraining failed"},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
                
        except Exception as e:
            logger.error(f"Error during retraining: {e}", exc_info=True)
            if 'retrain_log' in locals():
                retrain_log.status = 'failed'
                retrain_log.error_message = str(e)
                retrain_log.completed_at = timezone.now()
                retrain_log.save()
            
            return Response(
                {"error": f"Retraining failed: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )