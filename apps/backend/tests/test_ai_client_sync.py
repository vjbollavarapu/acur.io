"""
Test AI client sync wrappers.

Tests the synchronous wrappers for AI client functions.
"""

import pytest
from unittest.mock import Mock, patch
from decimal import Decimal
from datetime import date

from core.services.ai_client import reconcile_sync, classify_tax_sync, forecast_tax_sync, detect_anomalies_sync


@pytest.mark.django_db
class TestAIClientSync:
    """Test cases for AI client sync wrappers."""
    
    def test_reconcile_sync_success(self):
        """Test successful reconciliation sync wrapper."""
        # Mock the AI client response
        mock_response = {
            'matches': [
                {
                    'transaction_id': 'test-txn-1',
                    'matched_transaction_id': 'test-txn-2',
                    'confidence_score': 0.95,
                    'reasoning': 'High confidence match'
                }
            ],
            'unmatched': []
        }
        
        with patch('core.services.ai_client.ai_client.reconcile_transactions') as mock_reconcile:
            mock_reconcile.return_value = mock_response
            
            payload = {"transactions": [{"id": "test-txn-1", "amount": 100.0}]}
            result = reconcile_sync(payload)
            
            assert result == mock_response
            mock_reconcile.assert_called_once_with(payload)
    
    def test_reconcile_sync_error(self):
        """Test reconciliation sync wrapper with error."""
        with patch('core.services.ai_client.ai_client.reconcile_transactions') as mock_reconcile:
            mock_reconcile.side_effect = Exception("AI Engine unavailable")
            
            payload = {"transactions": [{"id": "test-txn-1", "amount": 100.0}]}
            
            with pytest.raises(Exception) as exc_info:
                reconcile_sync(payload)
            
            assert "AI Engine unavailable" in str(exc_info.value)
    
    def test_classify_tax_sync_success(self):
        """Test successful tax classification sync wrapper."""
        mock_response = {
            'category': 'SALES_TAX',
            'confidence_score': 0.88,
            'reasoning': 'Based on transaction description'
        }
        
        with patch('core.services.ai_client.ai_client.classify_tax') as mock_classify:
            mock_classify.return_value = mock_response
            
            payload = {"description": "Office supplies purchase", "amount": 50.0}
            result = classify_tax_sync(payload)
            
            assert result == mock_response
            mock_classify.assert_called_once_with(payload)
    
    def test_forecast_tax_sync_success(self):
        """Test successful tax forecasting sync wrapper."""
        mock_response = {
            'forecast': {
                'next_quarter': 15000.0,
                'next_year': 60000.0
            },
            'confidence_score': 0.85,
            'reasoning': 'Based on historical data'
        }
        
        with patch('core.services.ai_client.ai_client.forecast_tax') as mock_forecast:
            mock_forecast.return_value = mock_response
            
            payload = {"historical_data": [], "period": "quarterly"}
            result = forecast_tax_sync(payload)
            
            assert result == mock_response
            mock_forecast.assert_called_once_with(payload)
    
    def test_detect_anomalies_sync_success(self):
        """Test successful anomaly detection sync wrapper."""
        mock_response = {
            'anomalies': [
                {
                    'transaction_id': 'test-txn-1',
                    'anomaly_type': 'UNUSUAL_AMOUNT',
                    'confidence_score': 0.92,
                    'reasoning': 'Amount significantly higher than average'
                }
            ],
            'total_checked': 100,
            'anomaly_count': 1
        }
        
        with patch('core.services.ai_client.ai_client.detect_anomalies') as mock_detect:
            mock_detect.return_value = mock_response
            
            payload = {"transactions": [{"id": "test-txn-1", "amount": 10000.0}]}
            result = detect_anomalies_sync(payload)
            
            assert result == mock_response
            mock_detect.assert_called_once_with(payload)
    
    def test_sync_wrappers_with_real_data(self, tenant_a):
        """Test sync wrappers with realistic transaction data."""
        from reconciliation.models import Transaction
        
        # Create test transaction
        transaction = Transaction.objects.create(
            tenant_id=tenant_a.id,
            source="BANK",
            reference_no="TXN-SYNC-001",
            amount=Decimal("1000.00"),
            currency="USD",
            txn_date=date.today(),
            status="unmatched"
        )
        
        # Mock AI response
        mock_response = {
            'matches': [
                {
                    'transaction_id': str(transaction.id),
                    'matched_transaction_id': 'matched-txn-001',
                    'confidence_score': 0.95,
                    'reasoning': 'Amount and date match'
                }
            ]
        }
        
        with patch('core.services.ai_client.ai_client.reconcile_transactions') as mock_reconcile:
            mock_reconcile.return_value = mock_response
            
            payload = {
                "transactions": [{
                    "id": str(transaction.id),
                    "amount": float(transaction.amount),
                    "date": transaction.txn_date.isoformat(),
                    "description": transaction.description or '',
                    "source": transaction.source,
                    "reference_no": transaction.reference_no,
                    "currency": transaction.currency
                }]
            }
            
            result = reconcile_sync(payload)
            
            assert result == mock_response
            assert 'matches' in result
            assert len(result['matches']) == 1
            assert result['matches'][0]['confidence_score'] == 0.95
    
    def test_sync_wrappers_performance(self):
        """Test sync wrappers performance with multiple calls."""
        import time
        
        mock_response = {'result': 'success'}
        
        with patch('core.services.ai_client.ai_client.reconcile_transactions') as mock_reconcile:
            mock_reconcile.return_value = mock_response
            
            payload = {"transactions": []}
            
            # Test multiple calls
            start_time = time.time()
            for i in range(5):
                result = reconcile_sync(payload)
                assert result == mock_response
            
            end_time = time.time()
            duration = end_time - start_time
            
            # Should complete quickly (under 1 second for 5 calls)
            assert duration < 1.0
            assert mock_reconcile.call_count == 5
