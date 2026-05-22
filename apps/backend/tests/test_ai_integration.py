"""
AI Engine integration tests for the Acurio backend.

Tests AI reconciliation, classification, forecasting, and anomaly detection.
"""

import pytest
import json
from unittest.mock import patch, Mock
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from accounts.models import User, Tenant, Membership
from reconciliation.models import Transaction
from core.services.ai_client import (
    reconcile_transactions, classify_tax, forecast_tax, detect_anomalies
)


class AIEngineIntegrationTestCase(TestCase):
    """Test AI Engine integration."""
    
    def setUp(self):
        """Set up test data."""
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.tenant = Tenant.objects.create(
            name='Test Company',
            slug='test-company',
            email='company@example.com'
        )
        self.membership = Membership.objects.create(
            user=self.user,
            tenant=self.tenant,
            role='admin',
            is_active=True,
            is_primary=True
        )
        
        # Create test transactions
        self.transaction1 = Transaction.objects.create(
            tenant=self.tenant,
            source='BANK',
            reference_no='TXN-001',
            amount=100.00,
            currency='USD',
            txn_date='2024-01-01',
            status='unmatched'
        )
        self.transaction2 = Transaction.objects.create(
            tenant=self.tenant,
            source='INVOICE',
            reference_no='INV-001',
            amount=100.00,
            currency='USD',
            txn_date='2024-01-01',
            status='unmatched'
        )
    
    def authenticate_user(self):
        """Authenticate user for API requests."""
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
            HTTP_X_TENANT_ID=str(self.tenant.id)
        )
    
    @patch('core.services.ai_client.httpx.AsyncClient.post')
    async def test_ai_reconciliation_success(self, mock_post):
        """Test successful AI reconciliation."""
        # Mock AI Engine response
        mock_response = Mock()
        mock_response.json.return_value = {
            'status': 'SUCCESS',
            'result': {
                'matches': [
                    {
                        'transaction_id': str(self.transaction1.id),
                        'matched_to': 'INV-001',
                        'confidence_score': 0.95,
                        'reasoning': 'Amount and date match perfectly'
                    }
                ]
            },
            'confidence_score': 0.95,
            'reasoning': 'Strong match found'
        }
        mock_response.status_code = 200
        mock_post.return_value = mock_response
        
        # Test data
        payload = {
            'bank_transactions': [
                {
                    'id': str(self.transaction1.id),
                    'amount': 100.00,
                    'date': '2024-01-01',
                    'description': 'Payment'
                }
            ],
            'invoices': [
                {
                    'id': 'INV-001',
                    'amount': 100.00,
                    'date': '2024-01-01',
                    'description': 'Invoice #001'
                }
            ]
        }
        
        result = await reconcile_transactions(payload)
        
        self.assertEqual(result['status'], 'SUCCESS')
        self.assertIn('matches', result['result'])
        self.assertEqual(len(result['result']['matches']), 1)
        self.assertEqual(result['confidence_score'], 0.95)
    
    @patch('core.services.ai_client.httpx.AsyncClient.post')
    async def test_ai_reconciliation_failure(self, mock_post):
        """Test AI reconciliation failure."""
        # Mock AI Engine error response
        mock_response = Mock()
        mock_response.json.return_value = {
            'status': 'ERROR',
            'message': 'AI Engine unavailable'
        }
        mock_response.status_code = 500
        mock_post.return_value = mock_response
        
        payload = {
            'bank_transactions': [],
            'invoices': []
        }
        
        result = await reconcile_transactions(payload)
        
        self.assertEqual(result['status'], 'ERROR')
        self.assertIn('message', result)
    
    @patch('core.services.ai_client.httpx.AsyncClient.post')
    async def test_ai_tax_classification(self, mock_post):
        """Test AI tax classification."""
        # Mock AI Engine response
        mock_response = Mock()
        mock_response.json.return_value = {
            'status': 'SUCCESS',
            'result': {
                'category': 'Office Supplies',
                'subcategory': 'Stationery',
                'tax_rate': 0.10,
                'deductible': True
            },
            'confidence_score': 0.88,
            'reasoning': 'Transaction description matches office supplies pattern'
        }
        mock_response.status_code = 200
        mock_post.return_value = mock_response
        
        payload = {
            'transaction_description': 'Office supplies purchase',
            'amount': 50.00,
            'context': {'merchant': 'Office Depot'}
        }
        
        result = await classify_tax(payload)
        
        self.assertEqual(result['status'], 'SUCCESS')
        self.assertEqual(result['result']['category'], 'Office Supplies')
        self.assertEqual(result['result']['tax_rate'], 0.10)
        self.assertTrue(result['result']['deductible'])
    
    @patch('core.services.ai_client.httpx.AsyncClient.post')
    async def test_ai_forecasting(self, mock_post):
        """Test AI tax forecasting."""
        # Mock AI Engine response
        mock_response = Mock()
        mock_response.json.return_value = {
            'status': 'SUCCESS',
            'result': {
                'forecast_period': 30,
                'predicted_tax_liability': 5000.00,
                'confidence_interval': {
                    'lower': 4500.00,
                    'upper': 5500.00
                },
                'trends': ['increasing', 'seasonal']
            },
            'confidence_score': 0.82,
            'reasoning': 'Based on historical patterns and seasonal trends'
        }
        mock_response.status_code = 200
        mock_post.return_value = mock_response
        
        payload = {
            'transactions': [
                {'amount': 1000.00, 'date': '2024-01-01', 'category': 'revenue'},
                {'amount': 2000.00, 'date': '2024-01-02', 'category': 'revenue'}
            ],
            'tax_filings': [
                {'amount': 500.00, 'date': '2024-01-01', 'type': 'quarterly'}
            ],
            'forecast_period': 30
        }
        
        result = await forecast_tax(payload)
        
        self.assertEqual(result['status'], 'SUCCESS')
        self.assertEqual(result['result']['predicted_tax_liability'], 5000.00)
        self.assertIn('confidence_interval', result['result'])
    
    @patch('core.services.ai_client.httpx.AsyncClient.post')
    async def test_ai_anomaly_detection(self, mock_post):
        """Test AI anomaly detection."""
        # Mock AI Engine response
        mock_response = Mock()
        mock_response.json.return_value = {
            'status': 'SUCCESS',
            'result': {
                'anomalies': [
                    {
                        'transaction_id': str(self.transaction1.id),
                        'anomaly_type': 'unusual_amount',
                        'severity': 'high',
                        'description': 'Amount is 3x higher than usual'
                    }
                ],
                'risk_score': 0.75
            },
            'confidence_score': 0.90,
            'reasoning': 'Statistical analysis detected unusual patterns'
        }
        mock_response.status_code = 200
        mock_post.return_value = mock_response
        
        payload = {
            'transactions': [
                {
                    'id': str(self.transaction1.id),
                    'amount': 10000.00,
                    'date': '2024-01-01',
                    'description': 'Large payment'
                }
            ],
            'detection_sensitivity': 0.1
        }
        
        result = await detect_anomalies(payload)
        
        self.assertEqual(result['status'], 'SUCCESS')
        self.assertIn('anomalies', result['result'])
        self.assertEqual(len(result['result']['anomalies']), 1)
        self.assertEqual(result['result']['anomalies'][0]['anomaly_type'], 'unusual_amount')
    
    def test_ai_health_check(self):
        """Test AI Engine health check."""
        self.authenticate_user()
        
        url = reverse('ai-health')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('status', response.data)
    
    def test_ai_reconciliation_endpoint(self):
        """Test AI reconciliation endpoint."""
        self.authenticate_user()
        
        url = reverse('ai-reconcile')
        data = {
            'bank_transactions': [
                {
                    'amount': 100.00,
                    'date': '2024-01-01',
                    'description': 'Payment'
                }
            ],
            'invoices': [
                {
                    'amount': 100.00,
                    'date': '2024-01-01',
                    'description': 'Invoice #001'
                }
            ]
        }
        
        with patch('core.services.ai_client.reconcile_transactions') as mock_reconcile:
            mock_reconcile.return_value = {
                'status': 'SUCCESS',
                'result': {'matches': []},
                'confidence_score': 0.95,
                'reasoning': 'Test reasoning'
            }
            
            response = self.client.post(url, data, format='json')
            
            self.assertEqual(response.status_code, status.HTTP_200_OK)
            self.assertIn('task_id', response.data)
    
    def test_ai_classification_endpoint(self):
        """Test AI classification endpoint."""
        self.authenticate_user()
        
        url = reverse('ai-classify')
        data = {
            'transaction_description': 'Office supplies',
            'amount': 50.00,
            'context': {'merchant': 'Office Depot'}
        }
        
        with patch('core.services.ai_client.classify_tax') as mock_classify:
            mock_classify.return_value = {
                'status': 'SUCCESS',
                'result': {
                    'category': 'Office Supplies',
                    'tax_rate': 0.10,
                    'deductible': True
                },
                'confidence_score': 0.88,
                'reasoning': 'Test reasoning'
            }
            
            response = self.client.post(url, data, format='json')
            
            self.assertEqual(response.status_code, status.HTTP_200_OK)
            self.assertIn('task_id', response.data)
    
    def test_ai_forecast_endpoint(self):
        """Test AI forecast endpoint."""
        self.authenticate_user()
        
        url = reverse('ai-forecast')
        data = {
            'transactions': [
                {'amount': 1000.00, 'date': '2024-01-01', 'category': 'revenue'}
            ],
            'tax_filings': [
                {'amount': 500.00, 'date': '2024-01-01', 'type': 'quarterly'}
            ],
            'forecast_period': 30
        }
        
        with patch('core.services.ai_client.forecast_tax') as mock_forecast:
            mock_forecast.return_value = {
                'status': 'SUCCESS',
                'result': {
                    'predicted_tax_liability': 5000.00,
                    'confidence_interval': {'lower': 4500.00, 'upper': 5500.00}
                },
                'confidence_score': 0.82,
                'reasoning': 'Test reasoning'
            }
            
            response = self.client.post(url, data, format='json')
            
            self.assertEqual(response.status_code, status.HTTP_200_OK)
            self.assertIn('task_id', response.data)
    
    def test_ai_anomaly_endpoint(self):
        """Test AI anomaly detection endpoint."""
        self.authenticate_user()
        
        url = reverse('ai-anomaly')
        data = {
            'transactions': [
                {
                    'amount': 10000.00,
                    'date': '2024-01-01',
                    'description': 'Large payment'
                }
            ],
            'detection_sensitivity': 0.1
        }
        
        with patch('core.services.ai_client.detect_anomalies') as mock_anomaly:
            mock_anomaly.return_value = {
                'status': 'SUCCESS',
                'result': {
                    'anomalies': [
                        {
                            'anomaly_type': 'unusual_amount',
                            'severity': 'high',
                            'description': 'Amount is unusually high'
                        }
                    ],
                    'risk_score': 0.75
                },
                'confidence_score': 0.90,
                'reasoning': 'Test reasoning'
            }
            
            response = self.client.post(url, data, format='json')
            
            self.assertEqual(response.status_code, status.HTTP_200_OK)
            self.assertIn('task_id', response.data)


@pytest.mark.django_db
class AIClientTestCase:
    """Test AI client functionality."""
    
    @pytest.mark.asyncio
    async def test_reconcile_transactions_sync(self):
        """Test synchronous reconciliation wrapper."""
        with patch('core.services.ai_client.reconcile_transactions') as mock_reconcile:
            mock_reconcile.return_value = {
                'status': 'SUCCESS',
                'result': {'matches': []},
                'confidence_score': 0.95,
                'reasoning': 'Test reasoning'
            }
            
            from core.services.ai_client import reconcile_sync
            
            payload = {'bank_transactions': [], 'invoices': []}
            result = reconcile_sync(payload)
            
            assert result['status'] == 'SUCCESS'
            assert result['confidence_score'] == 0.95
    
    @pytest.mark.asyncio
    async def test_classify_tax_sync(self):
        """Test synchronous tax classification wrapper."""
        with patch('core.services.ai_client.classify_tax') as mock_classify:
            mock_classify.return_value = {
                'status': 'SUCCESS',
                'result': {'category': 'Office Supplies', 'tax_rate': 0.10},
                'confidence_score': 0.88,
                'reasoning': 'Test reasoning'
            }
            
            from core.services.ai_client import classify_sync
            
            payload = {'transaction_description': 'Office supplies', 'amount': 50.00}
            result = classify_sync(payload)
            
            assert result['status'] == 'SUCCESS'
            assert result['result']['category'] == 'Office Supplies'
    
    @pytest.mark.asyncio
    async def test_forecast_tax_sync(self):
        """Test synchronous tax forecasting wrapper."""
        with patch('core.services.ai_client.forecast_tax') as mock_forecast:
            mock_forecast.return_value = {
                'status': 'SUCCESS',
                'result': {'predicted_tax_liability': 5000.00},
                'confidence_score': 0.82,
                'reasoning': 'Test reasoning'
            }
            
            from core.services.ai_client import forecast_sync
            
            payload = {'transactions': [], 'forecast_period': 30}
            result = forecast_sync(payload)
            
            assert result['status'] == 'SUCCESS'
            assert result['result']['predicted_tax_liability'] == 5000.00