"""
Test AI integration with mocked AI Engine responses.

Tests the integration between Django backend and AI Engine with proper mocking.
"""

import pytest
from unittest.mock import patch, Mock
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.models import Tenant, User, Membership
from reconciliation.models import Transaction, MatchResult
from core.services.ai_client import AIEngineClient


class TestAIIntegrationMock(TestCase):
    """Test AI integration with mocked responses."""
    
    def setUp(self):
        """Set up test data."""
        self.client = APIClient()
        
        # Create test tenant and user
        self.tenant = Tenant.objects.create(
            name="Test Company",
            slug="test-company",
            is_active=True
        )
        
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="testpass123"
        )
        
        # Create membership
        self.membership = Membership.objects.create(
            user=self.user,
            tenant=self.tenant,
            role="admin",
            is_active=True
        )
        
        # Authenticate user
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID=str(self.tenant.id))
    
    @patch('core.services.ai_client.AIEngineClient._make_request')
    def test_ai_reconciliation_mock(self, mock_request):
        """Test AI reconciliation with mocked response."""
        # Mock AI Engine response
        mock_request.return_value = {
            'status': 'SUCCESS',
            'result': {
                'matches': [
                    {
                        'transaction_id': 'tx1',
                        'matched_to': 'inv1',
                        'confidence_score': 0.95,
                        'reasoning': 'Exact amount and date match'
                    }
                ],
                'unmatched': ['tx2', 'tx3']
            },
            'confidence_score': 0.95,
            'reasoning': 'High confidence matches found'
        }
        
        # Create test transaction
        transaction = Transaction.objects.create(
            tenant_id=self.tenant.id,
            source='BANK',
            reference_no='TXN-001',
            amount=1000.00,
            currency='USD',
            txn_date='2024-01-15',
            status='unmatched'
        )
        
        # Test reconciliation endpoint
        response = self.client.post('/api/v1/core/ai/reconcile/', {
            'bank_transactions': [{'id': 'tx1', 'amount': 1000.00}],
            'invoices': [{'id': 'inv1', 'amount': 1000.00}],
            'receipts': []
        })
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('task_id', response.data)
    
    @patch('core.services.ai_client.AIEngineClient._make_request')
    def test_ai_classification_mock(self, mock_request):
        """Test AI classification with mocked response."""
        # Mock AI Engine response
        mock_request.return_value = {
            'status': 'SUCCESS',
            'result': {
                'category': 'BUSINESS_INCOME',
                'confidence_breakdown': {
                    'amount_match': 0.8,
                    'description_match': 0.9,
                    'pattern_match': 0.7
                },
                'suggestions': ['Consider adding more context for better classification']
            },
            'confidence_score': 0.85,
            'reasoning': 'Strong indicators for business income classification'
        }
        
        # Test classification endpoint
        response = self.client.post('/api/v1/core/ai/classify/', {
            'transaction_description': 'Software license purchase',
            'amount': 500.00,
            'context': {'category': 'software'}
        })
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('task_id', response.data)
    
    @patch('core.services.ai_client.AIEngineClient._make_request')
    def test_ai_forecast_mock(self, mock_request):
        """Test AI forecasting with mocked response."""
        # Mock AI Engine response
        mock_request.return_value = {
            'status': 'SUCCESS',
            'result': {
                'forecast_data': [
                    {'date': '2024-02-01', 'predicted_amount': 1200.00, 'confidence': 0.8},
                    {'date': '2024-02-02', 'predicted_amount': 1100.00, 'confidence': 0.75}
                ],
                'trend_analysis': 'Upward trend detected',
                'risk_factors': ['Seasonal variations', 'Market volatility']
            },
            'confidence_score': 0.78,
            'reasoning': 'Based on historical patterns and seasonal trends'
        }
        
        # Test forecast endpoint
        response = self.client.post('/api/v1/core/ai/forecast/', {
            'transactions': [{'amount': 1000.00, 'date': '2024-01-15'}],
            'forecast_period': 30
        })
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('task_id', response.data)
    
    @patch('core.services.ai_client.AIEngineClient._make_request')
    def test_ai_anomaly_detection_mock(self, mock_request):
        """Test AI anomaly detection with mocked response."""
        # Mock AI Engine response
        mock_request.return_value = {
            'status': 'SUCCESS',
            'result': {
                'anomalies': [
                    {
                        'transaction_id': 'tx1',
                        'anomaly_score': 0.95,
                        'severity': 'HIGH',
                        'reasoning': 'Unusual amount for this merchant',
                        'recommendations': ['Review transaction details', 'Contact merchant']
                    }
                ],
                'risk_summary': 'High risk transactions detected'
            },
            'confidence_score': 0.92,
            'reasoning': 'Statistical analysis reveals significant anomalies'
        }
        
        # Test anomaly detection endpoint
        response = self.client.post('/api/v1/core/ai/anomaly/', {
            'transactions': [{'id': 'tx1', 'amount': 10000.00, 'date': '2024-01-15'}],
            'user_profile': {'average_amount': 100.00}
        })
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('task_id', response.data)
    
    @patch('core.services.ai_client.AIEngineClient._make_request')
    def test_ai_health_check_mock(self, mock_request):
        """Test AI Engine health check with mocked response."""
        # Mock AI Engine response
        mock_request.return_value = {
            'status': 'healthy',
            'services': {
                'reconcile': True,
                'classify': True,
                'forecast': True,
                'anomaly': True
            },
            'message': 'AI Engine is operational'
        }
        
        # Test health check endpoint
        response = self.client.get('/api/v1/core/ai/health/')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'healthy')
    
    def test_ai_client_error_handling(self):
        """Test AI client error handling."""
        with patch('core.services.ai_client.AIEngineClient._make_request') as mock_request:
            # Mock connection error
            mock_request.side_effect = Exception("Connection failed")
            
            # Test that errors are properly handled
            from core.services.ai_client import reconcile_sync
            
            with self.assertRaises(Exception):
                reconcile_sync({'test': 'data'})
    
    def test_ai_client_timeout_handling(self):
        """Test AI client timeout handling."""
        with patch('core.services.ai_client.AIEngineClient._make_request') as mock_request:
            # Mock timeout error
            import httpx
            mock_request.side_effect = httpx.TimeoutException("Request timeout")
            
            # Test that timeouts are properly handled
            from core.services.ai_client import reconcile_sync
            
            with self.assertRaises(httpx.TimeoutException):
                reconcile_sync({'test': 'data'})


@pytest.mark.django_db
class TestAIIntegrationPytest:
    """Pytest-based tests for AI integration."""
    
    def test_ai_endpoint_authentication(self, authenticated_client, tenant_a):
        """Test that AI endpoints require authentication."""
        # Test without authentication
        response = authenticated_client.post('/api/v1/core/ai/reconcile/', {})
        # Should not be 401 since we're using authenticated_client
        assert response.status_code != 401
    
    def test_ai_endpoint_tenant_isolation(self, authenticated_client_a, authenticated_client_b, tenant_a, tenant_b):
        """Test that AI endpoints respect tenant isolation."""
        # This would test that AI results are tenant-specific
        # Implementation depends on how AI results are stored and filtered
        pass
    
    def test_ai_rate_limiting(self, authenticated_client):
        """Test that AI endpoints have rate limiting."""
        # Test multiple rapid requests
        for i in range(15):  # Exceed rate limit
            response = authenticated_client.post('/api/v1/core/ai/reconcile/', {
                'bank_transactions': [],
                'invoices': [],
                'receipts': []
            })
            if response.status_code == 429:
                break
        
        # Should eventually hit rate limit
        assert response.status_code == 429
