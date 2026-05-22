"""
API tests for AI Engine.

Tests the FastAPI endpoints and service integration.
"""

import pytest
import asyncio
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch

from main import app
from schemas import (
    ReconcileRequest, ClassifyRequest, ForecastRequest, AnomalyRequest,
    BankTransaction, Invoice, Receipt, Transaction
)
from datetime import datetime


@pytest.fixture
def client():
    """Test client for FastAPI app."""
    return TestClient(app)


@pytest.fixture
def sample_bank_transaction():
    """Sample bank transaction for testing."""
    return BankTransaction(
        id="tx1",
        amount=1000.0,
        date=datetime.now(),
        description="Payment to ABC Corp",
        bank_account="acc1",
        transaction_type="debit"
    )


@pytest.fixture
def sample_invoice():
    """Sample invoice for testing."""
    return Invoice(
        id="inv1",
        amount=1000.0,
        date=datetime.now(),
        description="Invoice from ABC Corp",
        invoice_number="INV-001",
        vendor="ABC Corp"
    )


@pytest.fixture
def sample_transaction():
    """Sample transaction for testing."""
    return Transaction(
        id="tx1",
        amount=1000.0,
        date=datetime.now(),
        description="Test transaction"
    )


class TestHealthEndpoint:
    """Test health check endpoint."""
    
    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        
        data = response.json()
        assert "status" in data
        assert "services" in data
        assert "message" in data


class TestReconcileEndpoint:
    """Test reconciliation endpoint."""
    
    def test_reconcile_endpoint(self, client, sample_bank_transaction, sample_invoice):
        """Test reconciliation endpoint."""
        request_data = ReconcileRequest(
            bank_transactions=[sample_bank_transaction],
            invoices=[sample_invoice],
            receipts=[]
        )
        
        with patch('main.reconcile_service') as mock_service:
            mock_service.is_loaded.return_value = True
            mock_service.reconcile = AsyncMock(return_value={
                'matches': [],
                'unmatched_transactions': ['tx1'],
                'reconciliation_summary': {'total_transactions': 1},
                'confidence_score': 0.8,
                'reasoning': 'Test reconciliation',
                'processing_time_ms': 100,
                'model_version': '1.0.0'
            })
            
            response = client.post("/reconcile", json=request_data.dict())
            assert response.status_code == 200
            
            data = response.json()
            assert "matches" in data
            assert "confidence_score" in data


class TestClassifyEndpoint:
    """Test classification endpoint."""
    
    def test_classify_endpoint(self, client):
        """Test classification endpoint."""
        request_data = ClassifyRequest(
            transaction_description="Office supplies purchase",
            amount=250.0
        )
        
        with patch('main.classify_service') as mock_service:
            mock_service.is_loaded.return_value = True
            mock_service.classify = AsyncMock(return_value={
                'tax_category': 'deductible_expense',
                'confidence_breakdown': {'deductible_expense': 0.8},
                'suggested_actions': ['Keep receipt for tax deduction'],
                'compliance_notes': 'Verify expense is business-related',
                'confidence_score': 0.8,
                'reasoning': 'Classified as deductible expense',
                'processing_time_ms': 50,
                'model_version': '1.0.0'
            })
            
            response = client.post("/classify", json=request_data.dict())
            assert response.status_code == 200
            
            data = response.json()
            assert "tax_category" in data
            assert "confidence_score" in data


class TestForecastEndpoint:
    """Test forecasting endpoint."""
    
    def test_forecast_endpoint(self, client, sample_transaction):
        """Test forecasting endpoint."""
        request_data = ForecastRequest(
            historical_data=[sample_transaction],
            forecast_period=30,
            forecast_type="cashflow"
        )
        
        with patch('main.forecast_service') as mock_service:
            mock_service.is_loaded.return_value = True
            mock_service.forecast = AsyncMock(return_value={
                'forecast_data': [
                    {
                        'date': '2024-02-01T00:00:00',
                        'predicted_amount': 1000.0,
                        'confidence': 0.7,
                        'category': 'cashflow',
                        'description': 'Predicted cashflow'
                    }
                ],
                'forecast_summary': {'total_predicted': 1000.0},
                'risk_factors': ['Limited historical data'],
                'recommendations': ['Gather more data'],
                'confidence_score': 0.7,
                'reasoning': 'Generated forecast using time series analysis',
                'processing_time_ms': 200,
                'model_version': '1.0.0'
            })
            
            response = client.post("/forecast", json=request_data.dict())
            assert response.status_code == 200
            
            data = response.json()
            assert "forecast_data" in data
            assert "confidence_score" in data


class TestAnomalyEndpoint:
    """Test anomaly detection endpoint."""
    
    def test_anomaly_endpoint(self, client, sample_transaction):
        """Test anomaly detection endpoint."""
        request_data = AnomalyRequest(
            transactions=[sample_transaction],
            user_profile={'average_transaction_amount': 100.0}
        )
        
        with patch('main.anomaly_service') as mock_service:
            mock_service.is_loaded.return_value = True
            mock_service.detect_anomalies = AsyncMock(return_value={
                'anomalies': [
                    {
                        'transaction_id': 'tx1',
                        'anomaly_type': 'amount_outlier',
                        'severity': 'high',
                        'description': 'Large transaction amount',
                        'risk_score': 0.8,
                        'suggested_actions': ['Verify transaction']
                    }
                ],
                'risk_summary': {'overall_risk': 'high', 'anomaly_count': 1},
                'recommendations': ['Review flagged transactions'],
                'confidence_score': 0.8,
                'reasoning': 'Detected anomalies using statistical methods',
                'processing_time_ms': 150,
                'model_version': '1.0.0'
            })
            
            response = client.post("/anomaly", json=request_data.dict())
            assert response.status_code == 200
            
            data = response.json()
            assert "anomalies" in data
            assert "confidence_score" in data


class TestServiceUnavailable:
    """Test service unavailable scenarios."""
    
    def test_reconcile_service_unavailable(self, client, sample_bank_transaction, sample_invoice):
        """Test reconciliation when service is unavailable."""
        request_data = ReconcileRequest(
            bank_transactions=[sample_bank_transaction],
            invoices=[sample_invoice],
            receipts=[]
        )
        
        with patch('main.reconcile_service') as mock_service:
            mock_service.is_loaded.return_value = False
            
            response = client.post("/reconcile", json=request_data.dict())
            assert response.status_code == 503
            assert "service not available" in response.json()["detail"]
    
    def test_classify_service_unavailable(self, client):
        """Test classification when service is unavailable."""
        request_data = ClassifyRequest(
            transaction_description="Test",
            amount=100.0
        )
        
        with patch('main.classify_service') as mock_service:
            mock_service.is_loaded.return_value = False
            
            response = client.post("/classify", json=request_data.dict())
            assert response.status_code == 503
            assert "service not available" in response.json()["detail"]


class TestRootEndpoint:
    """Test root endpoint."""
    
    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert "endpoints" in data


@pytest.mark.asyncio
async def test_async_operations():
    """Test async operations."""
    # This test ensures async operations work correctly
    async def dummy_async_function():
        await asyncio.sleep(0.01)
        return "test"
    
    result = await dummy_async_function()
    assert result == "test"
