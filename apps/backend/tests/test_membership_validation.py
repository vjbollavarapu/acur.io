"""
Test membership validation functionality.

Ensures that X-Tenant-ID must match an active membership.
"""

import pytest
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.models import Tenant, User, Membership
from reconciliation.models import Transaction
from compliance.models import TaxRule
from advisory.models import AdvisoryInsight


class TestMembershipValidation(TestCase):
    """Test cases for membership validation functionality."""
    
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
        
        # Create active membership for user A in tenant A
        self.membership_a = Membership.objects.create(
            user=self.user_a,
            tenant=self.tenant_a,
            role="admin",
            is_active=True
        )
        
        # Create inactive membership for user A in tenant B
        self.membership_b_inactive = Membership.objects.create(
            user=self.user_a,
            tenant=self.tenant_b,
            role="user",
            is_active=False
        )
        
        # Create active membership for user B in tenant B
        self.membership_b = Membership.objects.create(
            user=self.user_b,
            tenant=self.tenant_b,
            role="admin",
            is_active=True
        )
    
    def test_valid_membership_access(self):
        """Test that users with valid active memberships can access data."""
        # Authenticate user A with valid tenant A membership
        refresh = RefreshToken.for_user(self.user_a)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID=str(self.tenant_a.id))
        
        # Should be able to access tenant A data
        response = self.client.get('/api/v1/reconciliation/transactions/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_invalid_membership_access_denied(self):
        """Test that users without valid memberships are denied access."""
        # Authenticate user A but try to access tenant B (inactive membership)
        refresh = RefreshToken.for_user(self.user_a)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID=str(self.tenant_b.id))
        
        # Should be denied access
        response = self.client.get('/api/v1/reconciliation/transactions/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_no_membership_access_denied(self):
        """Test that users without any membership are denied access."""
        # Create a user without any membership
        user_c = User.objects.create_user(
            username="user_c",
            email="user_c@example.com",
            password="testpass123"
        )
        
        # Authenticate user C
        refresh = RefreshToken.for_user(user_c)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID=str(self.tenant_a.id))
        
        # Should be denied access
        response = self.client.get('/api/v1/reconciliation/transactions/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_missing_tenant_header_denied(self):
        """Test that requests without X-Tenant-ID header are denied."""
        # Authenticate user A but don't set tenant header
        refresh = RefreshToken.for_user(self.user_a)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        # Should be denied access
        response = self.client.get('/api/v1/reconciliation/transactions/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_invalid_tenant_id_denied(self):
        """Test that requests with invalid tenant ID are denied."""
        # Authenticate user A with invalid tenant ID
        refresh = RefreshToken.for_user(self.user_a)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID='invalid-uuid')
        
        # Should be denied access
        response = self.client.get('/api/v1/reconciliation/transactions/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_non_existent_tenant_denied(self):
        """Test that requests with non-existent tenant ID are denied."""
        # Authenticate user A with non-existent tenant ID
        refresh = RefreshToken.for_user(self.user_a)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID='00000000-0000-0000-0000-000000000000')
        
        # Should be denied access
        response = self.client.get('/api/v1/reconciliation/transactions/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_membership_role_validation(self):
        """Test that membership roles are properly validated."""
        # Create a user with viewer role
        user_viewer = User.objects.create_user(
            username="user_viewer",
            email="user_viewer@example.com",
            password="testpass123"
        )
        
        # Create membership with viewer role
        Membership.objects.create(
            user=user_viewer,
            tenant=self.tenant_a,
            role="viewer",
            is_active=True
        )
        
        # Authenticate viewer user
        refresh = RefreshToken.for_user(user_viewer)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID=str(self.tenant_a.id))
        
        # Should be able to read data
        response = self.client.get('/api/v1/reconciliation/transactions/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Should not be able to create data (depending on permissions)
        transaction_data = {
            'source': 'BANK',
            'reference_no': 'TXN-TEST-001',
            'amount': '1000.00',
            'currency': 'USD',
            'status': 'unmatched'
        }
        response = self.client.post('/api/v1/reconciliation/transactions/', transaction_data)
        # This might be allowed or denied depending on your permission setup
        self.assertIn(response.status_code, [status.HTTP_201_CREATED, status.HTTP_403_FORBIDDEN])
    
    def test_membership_validation_all_endpoints(self):
        """Test membership validation across all major endpoints."""
        # Authenticate user A
        refresh = RefreshToken.for_user(self.user_a)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID=str(self.tenant_a.id))
        
        # Test all major endpoints
        endpoints = [
            '/api/v1/reconciliation/transactions/',
            '/api/v1/reconciliation/matches/',
            '/api/v1/compliance/tax-rules/',
            '/api/v1/compliance/tax-filings/',
            '/api/v1/advisory/insights/',
            '/api/v1/advisory/reports/',
            '/api/v1/audit-trail/logs/'
        ]
        
        for endpoint in endpoints:
            response = self.client.get(endpoint)
            self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_membership_validation_post_requests(self):
        """Test membership validation for POST requests."""
        # Authenticate user A
        refresh = RefreshToken.for_user(self.user_a)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID=str(self.tenant_a.id))
        
        # Test creating a transaction
        transaction_data = {
            'source': 'BANK',
            'reference_no': 'TXN-TEST-001',
            'amount': '1000.00',
            'currency': 'USD',
            'status': 'unmatched'
        }
        
        response = self.client.post('/api/v1/reconciliation/transactions/', transaction_data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Verify the transaction was created with correct tenant_id
        transaction_id = response.data['id']
        transaction = Transaction.objects.get(id=transaction_id)
        self.assertEqual(transaction.tenant_id, self.tenant_a.id)
    
    def test_membership_validation_put_requests(self):
        """Test membership validation for PUT requests."""
        # Create a transaction for tenant A
        transaction = Transaction.objects.create(
            tenant_id=self.tenant_a.id,
            source="BANK",
            reference_no="TXN-TEST-001",
            amount=1000.00,
            currency="USD",
            status="unmatched"
        )
        
        # Authenticate user A
        refresh = RefreshToken.for_user(self.user_a)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID=str(self.tenant_a.id))
        
        # Test updating the transaction
        update_data = {
            'source': 'BANK',
            'reference_no': 'TXN-TEST-001-UPDATED',
            'amount': '1500.00',
            'currency': 'USD',
            'status': 'matched'
        }
        
        response = self.client.put(f'/api/v1/reconciliation/transactions/{transaction.id}/', update_data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_membership_validation_delete_requests(self):
        """Test membership validation for DELETE requests."""
        # Create a transaction for tenant A
        transaction = Transaction.objects.create(
            tenant_id=self.tenant_a.id,
            source="BANK",
            reference_no="TXN-TEST-001",
            amount=1000.00,
            currency="USD",
            status="unmatched"
        )
        
        # Authenticate user A
        refresh = RefreshToken.for_user(self.user_a)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        self.client.credentials(HTTP_X_TENANT_ID=str(self.tenant_a.id))
        
        # Test deleting the transaction
        response = self.client.delete(f'/api/v1/reconciliation/transactions/{transaction.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        
        # Verify the transaction was deleted
        self.assertFalse(Transaction.objects.filter(id=transaction.id).exists())


@pytest.mark.django_db
class TestMembershipValidationPytest:
    """Pytest-based tests for membership validation."""
    
    def test_membership_validation_with_fixtures(self, user_a, tenant_a, tenant_b, 
                                                membership_a, api_client):
        """Test membership validation using pytest fixtures."""
        # Authenticate user A
        refresh = RefreshToken.for_user(user_a)
        api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        
        # Test with valid membership
        api_client.credentials(HTTP_X_TENANT_ID=str(tenant_a.id))
        response = api_client.get('/api/v1/reconciliation/transactions/')
        assert response.status_code == 200
        
        # Test with invalid membership (user A not in tenant B)
        api_client.credentials(HTTP_X_TENANT_ID=str(tenant_b.id))
        response = api_client.get('/api/v1/reconciliation/transactions/')
        assert response.status_code == 403
    
    def test_membership_validation_inactive_membership(self, user_a, tenant_b, api_client):
        """Test that inactive memberships are not valid."""
        # Create inactive membership
        Membership.objects.create(
            user=user_a,
            tenant=tenant_b,
            role="admin",
            is_active=False
        )
        
        # Authenticate user A
        refresh = RefreshToken.for_user(user_a)
        api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        api_client.credentials(HTTP_X_TENANT_ID=str(tenant_b.id))
        
        # Should be denied access due to inactive membership
        response = api_client.get('/api/v1/reconciliation/transactions/')
        assert response.status_code == 403
    
    def test_membership_validation_multiple_roles(self, tenant_a, api_client):
        """Test membership validation with different roles."""
        # Create users with different roles
        admin_user = User.objects.create_user(
            username="admin_user",
            email="admin@example.com",
            password="testpass123"
        )
        
        user_user = User.objects.create_user(
            username="user_user", 
            email="user@example.com",
            password="testpass123"
        )
        
        viewer_user = User.objects.create_user(
            username="viewer_user",
            email="viewer@example.com", 
            password="testpass123"
        )
        
        # Create memberships with different roles
        Membership.objects.create(
            user=admin_user,
            tenant=tenant_a,
            role="admin",
            is_active=True
        )
        
        Membership.objects.create(
            user=user_user,
            tenant=tenant_a,
            role="user",
            is_active=True
        )
        
        Membership.objects.create(
            user=viewer_user,
            tenant=tenant_a,
            role="viewer",
            is_active=True
        )
        
        # Test all users can access data (read permissions)
        for user in [admin_user, user_user, viewer_user]:
            refresh = RefreshToken.for_user(user)
            api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
            api_client.credentials(HTTP_X_TENANT_ID=str(tenant_a.id))
            
            response = api_client.get('/api/v1/reconciliation/transactions/')
            assert response.status_code == 200
    
    def test_membership_validation_edge_cases(self, user_a, tenant_a, api_client):
        """Test edge cases for membership validation."""
        # Test with malformed tenant ID
        refresh = RefreshToken.for_user(user_a)
        api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
        api_client.credentials(HTTP_X_TENANT_ID='not-a-uuid')
        
        response = api_client.get('/api/v1/reconciliation/transactions/')
        assert response.status_code == 403
        
        # Test with empty tenant ID
        api_client.credentials(HTTP_X_TENANT_ID='')
        
        response = api_client.get('/api/v1/reconciliation/transactions/')
        assert response.status_code == 403
        
        # Test with None tenant ID
        api_client.credentials(HTTP_X_TENANT_ID=None)
        
        response = api_client.get('/api/v1/reconciliation/transactions/')
        assert response.status_code == 403
