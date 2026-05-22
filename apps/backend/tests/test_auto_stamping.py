"""
Test auto-stamping functionality.

Ensures that tenant_id is automatically stamped on create operations.
"""

import pytest
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from decimal import Decimal
from datetime import date

from accounts.models import Tenant, User, Membership
from reconciliation.models import Transaction, MatchResult, ReconciliationBatch
from compliance.models import TaxRule, TaxFiling, TaxCategory
from advisory.models import AdvisoryInsight, AdvisoryReport, AdvisoryTemplate
from audit_trail.models import AuditLog


class TestAutoStamping(TestCase):
    """Test cases for auto-stamping functionality."""
    
    def setUp(self):
        """Set up test data."""
        self.client = APIClient()
        
        # Create tenant
        self.tenant = Tenant.objects.create(
            name="Test Company",
            slug="test-company",
            is_active=True
        )
        
        # Create user
        self.user = User.objects.create_user(
            username="test_user",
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
    
    def test_transaction_auto_stamping(self):
        """Test that tenant_id is auto-stamped on transaction creation."""
        # Authenticate user
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID=str(self.tenant.id))
        
        # Create transaction
        transaction_data = {
            'source': 'BANK',
            'reference_no': 'TXN-AUTO-001',
            'amount': '1000.00',
            'currency': 'USD',
            'status': 'unmatched'
        }
        
        response = self.client.post('/api/v1/reconciliation/transactions/', transaction_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Verify tenant_id was auto-stamped
        transaction_id = response.data['id']
        transaction = Transaction.objects.get(id=transaction_id)
        self.assertEqual(transaction.tenant_id, self.tenant.id)
    
    def test_tax_rule_auto_stamping(self):
        """Test that tenant_id is auto-stamped on tax rule creation."""
        # Authenticate user
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID=str(self.tenant.id))
        
        # Create tax rule
        tax_rule_data = {
            'country_code': 'US',
            'jurisdiction': 'California',
            'rule_name': 'Sales Tax',
            'rate': '0.0875',
            'effective_date': '2024-01-01'
        }
        
        response = self.client.post('/api/v1/compliance/tax-rules/', tax_rule_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Verify tenant_id was auto-stamped
        tax_rule_id = response.data['id']
        tax_rule = TaxRule.objects.get(id=tax_rule_id)
        self.assertEqual(tax_rule.tenant_id, self.tenant.id)
    
    def test_tax_filing_auto_stamping(self):
        """Test that tenant_id is auto-stamped on tax filing creation."""
        # Authenticate user
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID=str(self.tenant.id))
        
        # Create tax filing
        tax_filing_data = {
            'period_start': '2024-01-01',
            'period_end': '2024-03-31',
            'liability_amount': '5000.00',
            'filing_status': 'pending'
        }
        
        response = self.client.post('/api/v1/compliance/tax-filings/', tax_filing_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Verify tenant_id was auto-stamped
        tax_filing_id = response.data['id']
        tax_filing = TaxFiling.objects.get(id=tax_filing_id)
        self.assertEqual(tax_filing.tenant_id, self.tenant.id)
    
    def test_advisory_insight_auto_stamping(self):
        """Test that tenant_id is auto-stamped on advisory insight creation."""
        # Authenticate user
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID=str(self.tenant.id))
        
        # Create advisory insight
        insight_data = {
            'category': 'CASHFLOW',
            'recommendation': 'Optimize cash flow by reducing payment terms',
            'ai_reasoning': 'Based on analysis of payment patterns'
        }
        
        response = self.client.post('/api/v1/advisory/insights/', insight_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Verify tenant_id was auto-stamped
        insight_id = response.data['id']
        insight = AdvisoryInsight.objects.get(id=insight_id)
        self.assertEqual(insight.tenant_id, self.tenant.id)
    
    def test_audit_log_auto_stamping(self):
        """Test that tenant_id is auto-stamped on audit log creation."""
        # Authenticate user
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID=str(self.tenant.id))
        
        # Create audit log
        audit_log_data = {
            'action': 'CREATE',
            'resource_type': 'Transaction',
            'description': 'Created new transaction',
            'status': 'success'
        }
        
        response = self.client.post('/api/v1/audit-trail/logs/', audit_log_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Verify tenant_id was auto-stamped
        audit_log_id = response.data['id']
        audit_log = AuditLog.objects.get(id=audit_log_id)
        self.assertEqual(audit_log.tenant_id, self.tenant.id)
    
    def test_bulk_create_auto_stamping(self):
        """Test that tenant_id is auto-stamped on bulk create operations."""
        # Authenticate user
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID=str(self.tenant.id))
        
        # Create multiple transactions
        transactions_data = []
        for i in range(3):
            transactions_data.append({
                'source': 'BANK',
                'reference_no': f'TXN-BULK-{i+1:03d}',
                'amount': f'{1000 + i * 100}.00',
                'currency': 'USD',
                'status': 'unmatched'
            })
        
        # Bulk create transactions
        for transaction_data in transactions_data:
            response = self.client.post('/api/v1/reconciliation/transactions/', transaction_data)
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
            
            # Verify tenant_id was auto-stamped
            transaction_id = response.data['id']
            transaction = Transaction.objects.get(id=transaction_id)
            self.assertEqual(transaction.tenant_id, self.tenant.id)
    
    def test_auto_stamping_with_different_tenants(self):
        """Test that auto-stamping works correctly with different tenants."""
        # Create second tenant
        tenant_b = Tenant.objects.create(
            name="Company B",
            slug="company-b",
            is_active=True
        )
        
        # Create membership for user in tenant B
        Membership.objects.create(
            user=self.user,
            tenant=tenant_b,
            role="admin",
            is_active=True
        )
        
        # Authenticate user with tenant B
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID=str(tenant_b.id))
        
        # Create transaction for tenant B
        transaction_data = {
            'source': 'INVOICE',
            'reference_no': 'TXN-B-001',
            'amount': '2000.00',
            'currency': 'EUR',
            'status': 'matched'
        }
        
        response = self.client.post('/api/v1/reconciliation/transactions/', transaction_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Verify tenant_id was auto-stamped to tenant B
        transaction_id = response.data['id']
        transaction = Transaction.objects.get(id=transaction_id)
        self.assertEqual(transaction.tenant_id, tenant_b.id)
    
    def test_auto_stamping_model_level(self):
        """Test auto-stamping at the model level."""
        # Create transaction directly (bypassing API)
        transaction = Transaction.objects.create(
            tenant_id=self.tenant.id,
            source="BANK",
            reference_no="TXN-MODEL-001",
            amount=Decimal("1000.00"),
            currency="USD",
            status="unmatched"
        )
        
        # Verify tenant_id was set
        self.assertEqual(transaction.tenant_id, self.tenant.id)
        
        # Create tax rule directly
        tax_rule = TaxRule.objects.create(
            tenant_id=self.tenant.id,
            country_code="US",
            jurisdiction="California",
            rule_name="Sales Tax",
            rate=Decimal("0.0875"),
            effective_date=date.today()
        )
        
        # Verify tenant_id was set
        self.assertEqual(tax_rule.tenant_id, self.tenant.id)
    
    def test_auto_stamping_audit_fields(self):
        """Test that audit fields are also auto-stamped."""
        # Authenticate user
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID=str(self.tenant.id))
        
        # Create transaction
        transaction_data = {
            'source': 'BANK',
            'reference_no': 'TXN-AUDIT-001',
            'amount': '1000.00',
            'currency': 'USD',
            'status': 'unmatched'
        }
        
        response = self.client.post('/api/v1/reconciliation/transactions/', transaction_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Verify audit fields are set
        transaction_id = response.data['id']
        transaction = Transaction.objects.get(id=transaction_id)
        
        self.assertIsNotNone(transaction.created_at)
        self.assertIsNotNone(transaction.updated_at)
        self.assertEqual(transaction.tenant_id, self.tenant.id)


@pytest.mark.django_db
class TestAutoStampingPytest:
    """Pytest-based tests for auto-stamping functionality."""
    
    def test_auto_stamping_with_fixtures(self, tenant_a, user_a, membership_a, api_client):
        """Test auto-stamping using pytest fixtures."""
        # Authenticate user
        refresh = RefreshToken.for_user(user_a)
        api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        api_client.credentials(HTTP_X_TENANT_ID=str(tenant_a.id))
        
        # Create transaction
        transaction_data = {
            'source': 'BANK',
            'reference_no': 'TXN-FIXTURE-001',
            'amount': '1000.00',
            'currency': 'USD',
            'status': 'unmatched'
        }
        
        response = api_client.post('/api/v1/reconciliation/transactions/', transaction_data)
        assert response.status_code == 201
        
        # Verify tenant_id was auto-stamped
        transaction_id = response.data['id']
        transaction = Transaction.objects.get(id=transaction_id)
        assert transaction.tenant_id == tenant_a.id
    
    def test_auto_stamping_multiple_models(self, tenant_a, user_a, membership_a, api_client):
        """Test auto-stamping across multiple models."""
        # Authenticate user
        refresh = RefreshToken.for_user(user_a)
        api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        api_client.credentials(HTTP_X_TENANT_ID=str(tenant_a.id))
        
        # Test Transaction
        transaction_data = {
            'source': 'BANK',
            'reference_no': 'TXN-MULTI-001',
            'amount': '1000.00',
            'currency': 'USD',
            'status': 'unmatched'
        }
        response = api_client.post('/api/v1/reconciliation/transactions/', transaction_data)
        assert response.status_code == 201
        assert response.data['tenant_id'] == str(tenant_a.id)
        
        # Test TaxRule
        tax_rule_data = {
            'country_code': 'US',
            'jurisdiction': 'California',
            'rule_name': 'Sales Tax',
            'rate': '0.0875',
            'effective_date': '2024-01-01'
        }
        response = api_client.post('/api/v1/compliance/tax-rules/', tax_rule_data)
        assert response.status_code == 201
        assert response.data['tenant_id'] == str(tenant_a.id)
        
        # Test AdvisoryInsight
        insight_data = {
            'category': 'CASHFLOW',
            'recommendation': 'Optimize cash flow',
            'ai_reasoning': 'Based on analysis'
        }
        response = api_client.post('/api/v1/advisory/insights/', insight_data)
        assert response.status_code == 201
        assert response.data['tenant_id'] == str(tenant_a.id)
    
    def test_auto_stamping_edge_cases(self, tenant_a, user_a, membership_a, api_client):
        """Test auto-stamping edge cases."""
        # Authenticate user
        refresh = RefreshToken.for_user(user_a)
        api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        api_client.credentials(HTTP_X_TENANT_ID=str(tenant_a.id))
        
        # Test with minimal data
        transaction_data = {
            'source': 'BANK',
            'reference_no': 'TXN-MIN-001',
            'amount': '100.00',
            'currency': 'USD'
        }
        
        response = api_client.post('/api/v1/reconciliation/transactions/', transaction_data)
        assert response.status_code == 201
        assert response.data['tenant_id'] == str(tenant_a.id)
        
        # Test with maximum data
        transaction_data = {
            'source': 'BANK',
            'reference_no': 'TXN-MAX-001',
            'amount': '999999.99',
            'currency': 'USD',
            'status': 'unmatched',
            'description': 'Test transaction with maximum data'
        }
        
        response = api_client.post('/api/v1/reconciliation/transactions/', transaction_data)
        assert response.status_code == 201
        assert response.data['tenant_id'] == str(tenant_a.id)
    
    def test_auto_stamping_consistency(self, tenant_a, tenant_b, user_a, membership_a, api_client):
        """Test that auto-stamping is consistent across different tenants."""
        # Create membership for user in tenant B
        Membership.objects.create(
            user=user_a,
            tenant=tenant_b,
            role="admin",
            is_active=True
        )
        
        # Authenticate user
        refresh = RefreshToken.for_user(user_a)
        api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        # Test with tenant A
        api_client.credentials(HTTP_X_TENANT_ID=str(tenant_a.id))
        transaction_data = {
            'source': 'BANK',
            'reference_no': 'TXN-CONSISTENCY-A',
            'amount': '1000.00',
            'currency': 'USD'
        }
        response = api_client.post('/api/v1/reconciliation/transactions/', transaction_data)
        assert response.status_code == 201
        assert response.data['tenant_id'] == str(tenant_a.id)
        
        # Test with tenant B
        api_client.credentials(HTTP_X_TENANT_ID=str(tenant_b.id))
        transaction_data = {
            'source': 'BANK',
            'reference_no': 'TXN-CONSISTENCY-B',
            'amount': '2000.00',
            'currency': 'EUR'
        }
        response = api_client.post('/api/v1/reconciliation/transactions/', transaction_data)
        assert response.status_code == 201
        assert response.data['tenant_id'] == str(tenant_b.id)
    
    def test_auto_stamping_performance(self, tenant_a, user_a, membership_a, api_client):
        """Test auto-stamping performance with multiple creates."""
        # Authenticate user
        refresh = RefreshToken.for_user(user_a)
        api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        api_client.credentials(HTTP_X_TENANT_ID=str(tenant_a.id))
        
        # Create multiple transactions
        for i in range(10):
            transaction_data = {
                'source': 'BANK',
                'reference_no': f'TXN-PERF-{i+1:03d}',
                'amount': f'{1000 + i * 100}.00',
                'currency': 'USD'
            }
            
            response = api_client.post('/api/v1/reconciliation/transactions/', transaction_data)
            assert response.status_code == 201
            assert response.data['tenant_id'] == str(tenant_a.id)
        
        # Verify all transactions have correct tenant_id
        transactions = Transaction.objects.filter(reference_no__startswith='TXN-PERF')
        assert transactions.count() == 10
        for transaction in transactions:
            assert transaction.tenant_id == tenant_a.id
