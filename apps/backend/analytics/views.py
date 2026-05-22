"""
Analytics views for data aggregation and anomaly detection.

Provides endpoints for cross-module data analysis and AI-powered insights.
"""

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.db.models import Sum, Avg
from django.conf import settings
import requests
import logging

logger = logging.getLogger(__name__)


class AnomaliesDetectionView(APIView):
    """
    Anomaly detection endpoint.
    
    Aggregates numeric fields across modules and sends to AI Engine for analysis.
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Detect anomalies across all financial data modules."""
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
            
            # Aggregate data from different modules
            aggregated_data = self._aggregate_financial_data(tenant_id)
            
            # Send to AI Engine for anomaly detection
            ai_result = self._detect_anomalies_with_ai(aggregated_data)
            
            return Response({
                "status": "success",
                "message": "Anomaly detection completed",
                "data_sources": list(aggregated_data.keys()),
                "total_data_points": sum(len(values) for values in aggregated_data.values()),
                "anomalies": ai_result.get("anomalies", []),
                "anomaly_count": ai_result.get("count", 0),
                "confidence_score": ai_result.get("confidence_score", 0.0),
                "aggregated_data": aggregated_data
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Anomaly detection failed: {str(e)}")
            return Response(
                {"error": f"Anomaly detection failed: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def _aggregate_financial_data(self, tenant_id):
        """Aggregate numeric fields from all financial modules."""
        aggregated_data = {}
        
        try:
            # Bank Transaction amounts
            from reconciliation.models import BankTransaction
            bank_amounts = list(
                BankTransaction.objects.filter(tenant_id=tenant_id)
                .values_list('amount', flat=True)
            )
            aggregated_data['bank'] = [float(amount) for amount in bank_amounts if amount is not None]
            
        except Exception as e:
            logger.warning(f"Failed to aggregate bank transaction data: {e}")
            aggregated_data['bank'] = []
        
        try:
            # Bill amounts
            from reconciliation.models import Bill
            bill_amounts = list(
                Bill.objects.filter(tenant_id=tenant_id)
                .values_list('amount', flat=True)
            )
            aggregated_data['bills'] = [float(amount) for amount in bill_amounts if amount is not None]
            
        except Exception as e:
            logger.warning(f"Failed to aggregate bill data: {e}")
            aggregated_data['bills'] = []
        
        try:
            # Invoice amounts
            from reconciliation.models import Invoice
            invoice_amounts = list(
                Invoice.objects.filter(tenant_id=tenant_id)
                .values_list('amount', flat=True)
            )
            aggregated_data['invoices'] = [float(amount) for amount in invoice_amounts if amount is not None]
            
        except Exception as e:
            logger.warning(f"Failed to aggregate invoice data: {e}")
            aggregated_data['invoices'] = []
        
        try:
            # Trial Balance debit and credit totals
            from compliance.models import TrialBalance
            trial_balance_data = []
            
            # Get debit amounts
            debit_amounts = list(
                TrialBalance.objects.filter(tenant_id=tenant_id)
                .values_list('debit', flat=True)
            )
            trial_balance_data.extend([float(amount) for amount in debit_amounts if amount is not None])
            
            # Get credit amounts
            credit_amounts = list(
                TrialBalance.objects.filter(tenant_id=tenant_id)
                .values_list('credit', flat=True)
            )
            trial_balance_data.extend([float(amount) for amount in credit_amounts if amount is not None])
            
            aggregated_data['trial_balance'] = trial_balance_data
            
        except Exception as e:
            logger.warning(f"Failed to aggregate trial balance data: {e}")
            aggregated_data['trial_balance'] = []
        
        try:
            # Forecasted liabilities
            from compliance.models import ForecastResult
            forecast_amounts = list(
                ForecastResult.objects.filter(tenant_id=tenant_id)
                .values_list('forecast_amount', flat=True)
            )
            aggregated_data['forecast'] = [float(amount) for amount in forecast_amounts if amount is not None]
            
        except Exception as e:
            logger.warning(f"Failed to aggregate forecast data: {e}")
            aggregated_data['forecast'] = []
        
        # Filter out empty data sources
        aggregated_data = {k: v for k, v in aggregated_data.items() if v}
        
        return aggregated_data
    
    def _detect_anomalies_with_ai(self, data):
        """Send aggregated data to AI Engine for anomaly detection."""
        try:
            ai_engine_url = getattr(settings, 'AI_ENGINE_URL', 'http://localhost:8001')
            
            response = requests.post(
                f"{ai_engine_url}/anomalies/detect",
                json=data,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to connect to AI engine: {e}")
            return {
                "anomalies": [],
                "count": 0,
                "confidence_score": 0.0,
                "error": f"AI Engine connection failed: {str(e)}"
            }
        except Exception as e:
            logger.error(f"AI Engine request failed: {e}")
            return {
                "anomalies": [],
                "count": 0,
                "confidence_score": 0.0,
                "error": f"AI Engine request failed: {str(e)}"
            }