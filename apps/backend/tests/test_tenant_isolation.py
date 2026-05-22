"""
Test tenant isolation functionality.

Ensures that users in tenant A cannot see data from tenant B.
"""

import pytest
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from datetime import date

from accounts.models import Tenant, User, Membership
from reconciliation.models import Transaction, MatchResult, ReconciliationBatch
from compliance.models import TaxRule, TaxFiling, TaxCategory
from advisory.models import AdvisoryInsight, AdvisoryReport, AdvisoryTemplate
from audit_trail.models import AuditLog


class TestTenantIsolation(TestCase):
    """Test cases for tenant isolation functionality."""
    
    def setUp(self):
        """Set up test data."""
        self.client = APIClient()
        
        # Create tenants
        self.tenant_a = Tenant.objects.create(
            name="Company A",
            slug="company-a",
            is_active=True
        )
        
        self.tenant_b = Tenant.objects.create(
            name="Company B", 
            slug="company-b",
            is_active=True
        )
        
        # Create users
        self.user_a = User.objects.create_user(
            username="user_a",
            email="user_a@example.com",
            password="testpass123"
        )
        
        self.user_b = User.objects.create_user(
            username="user_b",
            email="user_b@example.com", 
            password="testpass123"
        )
        
        # Create memberships
        self.membership_a = Membership.objects.create(
            user=self.user_a,
            tenant=self.tenant_a,
            role="admin",
            is_active=True
        )
        
        self.membership_b = Membership.objects.create(
            user=self.user_b,
            tenant=self.tenant_b,
            role="admin",
            is_active=True
        )
        
        # Create transactions for tenant A
        self.transaction_a1 = Transaction.objects.create(
            tenant_id=self.tenant_a.id,
            source="BANK",
            reference_no="TXN-A-001",
            amount=1000.00,
            currency="USD",
            txn_date=date.today(),
            status="unmatched"
        )
        
        self.transaction_a2 = Transaction.objects.create(
            tenant_id=self.tenant_a.id,
            source="INVOICE",
            reference_no="TXN-A-002", 
            amount=1500.00,
            currency="USD",
            txn_date=date.today(),
            status="matched"
        )
        
        # Create transactions for tenant B
        self.transaction_b1 = Transaction.objects.create(
            tenant_id=self.tenant_b.id,
            source="BANK",
            reference_no="TXN-B-001",
            amount=2000.00,
            currency="EUR",
            txn_date=date.today(),
            status="unmatched"
        )
        
        self.transaction_b2 = Transaction.objects.create(
            tenant_id=self.tenant_b.id,
            source="RECEIPT",
            reference_no="TXN-B-002",
            amount=2500.00,
            currency="EUR",
            txn_date=date.today(),
            status="matched"
        )
        
        # Create tax rules for tenant A
        self.tax_rule_a = TaxRule.objects.create(
            tenant_id=self.tenant_a.id,
            country_code="US",
            jurisdiction="California",
            rule_name="Sales Tax",
            rate=0.0875,
            effective_date=date.today()
        )
        
        # Create tax rules for tenant B
        self.tax_rule_b = TaxRule.objects.create(
            tenant_id=self.tenant_b.id,
            country_code="CA",
            jurisdiction="Ontario",
            rule_name="GST",
            rate=0.13,
            effective_date=date.today()
        )
        
        # Create advisory insights for tenant A
        self.insight_a = AdvisoryInsight.objects.create(
            tenant_id=self.tenant_a.id,
            category="CASHFLOW",
            recommendation="Optimize cash flow",
            ai_reasoning="Based on analysis"
        )
        
        # Create advisory insights for tenant B
        self.insight_b = AdvisoryInsight.objects.create(
            tenant_id=self.tenant_b.id,
            category="TAX_OPTIMIZATION",
            recommendation="Tax optimization strategy",
            ai_reasoning="Market analysis"
        )
    
    def test_tenant_isolation_transactions(self):
        """Test that users can only see transactions from their own tenant."""
        # Authenticate user A
        refresh = RefreshToken.for_user(self.user_a)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID=str(self.tenant_a.id))
        
        # User A should only see tenant A transactions
        response = self.client.get('/api/v1/reconciliation/transactions/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        transaction_ids = [txn['id'] for txn in response.data['results']]
        self.assertIn(str(self.transaction_a1.id), transaction_ids)
        self.assertIn(str(self.transaction_a2.id), transaction_ids)
        self.assertNotIn(str(self.transaction_b1.id), transaction_ids)
        self.assertNotIn(str(self.transaction_b2.id), transaction_ids)
    
    def test_tenant_isolation_tax_rules(self):
        """Test that users can only see tax rules from their own tenant."""
        # Authenticate user A
        refresh = RefreshToken.for_user(self.user_a)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID=str(self.tenant_a.id))
        
        # User A should only see tenant A tax rules
        response = self.client.get('/api/v1/compliance/tax-rules/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        rule_ids = [rule['id'] for rule in response.data['results']]
        self.assertIn(str(self.tax_rule_a.id), rule_ids)
        self.assertNotIn(str(self.tax_rule_b.id), rule_ids)
    
    def test_tenant_isolation_advisory_insights(self):
        """Test that users can only see advisory insights from their own tenant."""
        # Authenticate user A
        refresh = RefreshToken.for_user(self.user_a)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID=str(self.tenant_a.id))
        
        # User A should only see tenant A insights
        response = self.client.get('/api/v1/advisory/insights/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        insight_ids = [insight['id'] for insight in response.data['results']]
        self.assertIn(str(self.insight_a.id), insight_ids)
        self.assertNotIn(str(self.insight_b.id), insight_ids)
    
    def test_tenant_isolation_cross_tenant_access_denied(self):
        """Test that users cannot access data from other tenants."""
        # Authenticate user A
        refresh = RefreshToken.for_user(self.user_a)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        # Try to access tenant B's data with tenant A's credentials
        self.client.credentials(HTTP_X_TENANT_ID=str(self.tenant_b.id))
        
        # Should not be able to access tenant B's transactions
        response = self.client.get('/api/v1/reconciliation/transactions/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_tenant_isolation_audit_logs(self):
        """Test that audit logs are properly isolated by tenant."""
        # Create audit logs for both tenants
        audit_log_a = AuditLog.objects.create(
            tenant_id=self.tenant_a.id,
            action="CREATE",
            resource_type="Transaction",
            description="Created transaction",
            user_id=str(self.user_a.id),
            user_email=self.user_a.email
        )
        
        audit_log_b = AuditLog.objects.create(
            tenant_id=self.tenant_b.id,
            action="CREATE", 
            resource_type="Transaction",
            description="Created transaction",
            user_id=str(self.user_b.id),
            user_email=self.user_b.email
        )
        
        # Authenticate user A
        refresh = RefreshToken.for_user(self.user_a)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID=str(self.tenant_a.id))
        
        # User A should only see tenant A audit logs
        response = self.client.get('/api/v1/audit-trail/logs/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        log_ids = [log['id'] for log in response.data['results']]
        self.assertIn(str(audit_log_a.id), log_ids)
        self.assertNotIn(str(audit_log_b.id), log_ids)
    
    def test_tenant_isolation_bulk_operations(self):
        """Test that bulk operations respect tenant isolation."""
        # Authenticate user A
        refresh = RefreshToken.for_user(self.user_a)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID=str(self.tenant_a.id))
        
        # Create multiple transactions for tenant A
        transactions_data = []
        for i in range(5):
            transactions_data.append({
                'source': 'BANK',
                'reference_no': f'TXN-A-BULK-{i+1:03d}',
                'amount': f'{1000 + i * 100}.00',
                'currency': 'USD',
                'status': 'unmatched'
            })
        
        # Bulk create should only affect tenant A
        response = self.client.post('/api/v1/reconciliation/transactions/', 
                                  transactions_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Verify all created transactions belong to tenant A
        created_transactions = Transaction.objects.filter(
            reference_no__startswith='TXN-A-BULK'
        )
        for transaction in created_transactions:
            self.assertEqual(transaction.tenant_id, self.tenant_a.id)
    
    def test_tenant_isolation_model_level(self):
        """Test tenant isolation at the model level."""
        # Test that Transaction model filters by tenant_id
        tenant_a_transactions = Transaction.objects.filter(tenant_id=self.tenant_a.id)
        tenant_b_transactions = Transaction.objects.filter(tenant_id=self.tenant_b.id)
        
        self.assertEqual(tenant_a_transactions.count(), 2)
        self.assertEqual(tenant_b_transactions.count(), 2)
        
        # Verify no cross-tenant data
        for transaction in tenant_a_transactions:
            self.assertEqual(transaction.tenant_id, self.tenant_a.id)
        
        for transaction in tenant_b_transactions:
            self.assertEqual(transaction.tenant_id, self.tenant_b.id)
    
    def test_tenant_isolation_viewset_filtering(self):
        """Test that ViewSets properly filter by tenant."""
        # Authenticate user A
        refresh = RefreshToken.for_user(self.user_a)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID=str(self.tenant_a.id))
        
        # Test all major endpoints
        endpoints = [
            '/api/v1/reconciliation/transactions/',
            '/api/v1/compliance/tax-rules/',
            '/api/v1/advisory/insights/',
            '/api/v1/audit-trail/logs/'
        ]
        
        for endpoint in endpoints:
            response = self.client.get(endpoint)
            self.assertEqual(response.status_code, status.HTTP_200_OK)
            
            # Verify all returned data belongs to tenant A
            if 'results' in response.data:
                for item in response.data['results']:
                    if 'tenant_id' in item:
                        self.assertEqual(item['tenant_id'], str(self.tenant_a.id))


@pytest.mark.django_db
class TestTenantIsolationPytest:
    """Pytest-based tests for tenant isolation."""
    
    def test_tenant_isolation_with_fixtures(self, tenant_a, tenant_b, transaction_a, transaction_b, 
                                           authenticated_client_a, authenticated_client_b):
        """Test tenant isolation using pytest fixtures."""
        # User A should only see tenant A transactions
        response = authenticated_client_a.get('/api/v1/reconciliation/transactions/')
        assert response.status_code == 200
        
        transaction_ids = [txn['id'] for txn in response.data['results']]
        assert str(transaction_a.id) in transaction_ids
        assert str(transaction_b.id) not in transaction_ids
        
        # User B should only see tenant B transactions
        response = authenticated_client_b.get('/api/v1/reconciliation/transactions/')
        assert response.status_code == 200
        
        transaction_ids = [txn['id'] for txn in response.data['results']]
        assert str(transaction_b.id) in transaction_ids
        assert str(transaction_a.id) not in transaction_ids
    
    def test_tenant_isolation_multiple_tenants(self, multiple_tenants, multiple_users, sample_transactions):
        """Test tenant isolation with multiple tenants."""
        # Create memberships for each user in their respective tenant
        memberships = []
        for i, (tenant, user) in enumerate(zip(multiple_tenants, multiple_users)):
            membership = Membership.objects.create(
                user=user,
                tenant=tenant,
                role="admin",
                is_active=True
            )
            memberships.append(membership)
        
        # Test that each user can only see their tenant's data
        for i, (tenant, user) in enumerate(zip(multiple_tenants, multiple_users)):
            client = APIClient()
            refresh = RefreshToken.for_user(user)
            client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
            client.credentials(HTTP_X_TENANT_ID=str(tenant.id))
            
            response = client.get('/api/v1/reconciliation/transactions/')
            assert response.status_code == 200
            
            # Verify all transactions belong to the correct tenant
            for transaction in response.data['results']:
                assert transaction['tenant_id'] == str(tenant.id)
    
    def test_tenant_isolation_edge_cases(self, tenant_a, tenant_b, user_a):
        """Test edge cases for tenant isolation."""
        # Test with invalid tenant ID
        client = APIClient()
        refresh = RefreshToken.for_user(user_a)
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        client.credentials(HTTP_X_TENANT_ID='invalid-uuid')
        
        response = client.get('/api/v1/reconciliation/transactions/')
        assert response.status_code == 403
        
        # Test with non-existent tenant ID
        fake_tenant_id = '00000000-0000-0000-0000-000000000000'
        client.credentials(HTTP_X_TENANT_ID=fake_tenant_id)
        
        response = client.get('/api/v1/reconciliation/transactions/')
        assert response.status_code == 403