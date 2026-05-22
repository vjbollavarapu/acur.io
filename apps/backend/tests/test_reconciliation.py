"""
Reconciliation tests for the Acurio backend.

Tests transaction reconciliation, AI integration, and match results.
"""

import pytest
import json
from decimal import Decimal
from datetime import date, datetime
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from accounts.models import User, Tenant, Membership
from reconciliation.models import Transaction, MatchResult, ReconciliationBatch, ReviewQueue
from reconciliation.serializers import TransactionSerializer, MatchResultSerializer


class ReconciliationTestCase(TestCase):
    """Test reconciliation functionality."""
    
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
            amount=Decimal('100.00'),
            currency='USD',
            txn_date=date.today(),
            status='unmatched'
        )
        self.transaction2 = Transaction.objects.create(
            tenant=self.tenant,
            source='INVOICE',
            reference_no='INV-001',
            amount=Decimal('100.00'),
            currency='USD',
            txn_date=date.today(),
            status='unmatched'
        )
    
    def authenticate_user(self):
        """Authenticate user for API requests."""
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
            HTTP_X_TENANT_ID=str(self.tenant.id)
        )
    
    def test_create_transaction(self):
        """Test creating a transaction."""
        self.authenticate_user()
        
        url = reverse('transaction-list')
        data = {
            'source': 'BANK',
            'reference_no': 'TXN-002',
            'amount': '150.00',
            'currency': 'USD',
            'txn_date': date.today().isoformat(),
            'description': 'Test transaction'
        }
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['source'], 'BANK')
        self.assertEqual(response.data['amount'], '150.00')
        self.assertTrue(Transaction.objects.filter(reference_no='TXN-002').exists())
    
    def test_list_transactions(self):
        """Test listing transactions."""
        self.authenticate_user()
        
        url = reverse('transaction-list')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 2)
    
    def test_get_transaction_detail(self):
        """Test getting transaction details."""
        self.authenticate_user()
        
        url = reverse('transaction-detail', kwargs={'pk': self.transaction1.id})
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['reference_no'], 'TXN-001')
    
    def test_update_transaction(self):
        """Test updating a transaction."""
        self.authenticate_user()
        
        url = reverse('transaction-detail', kwargs={'pk': self.transaction1.id})
        data = {'status': 'matched'}
        response = self.client.patch(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['status'], 'matched')
        self.transaction1.refresh_from_db()
        self.assertEqual(self.transaction1.status, 'matched')
    
    def test_ai_reconciliation(self):
        """Test AI reconciliation endpoint."""
        self.authenticate_user()
        
        url = reverse('transaction-run-ai-reconciliation', kwargs={'pk': self.transaction1.id})
        response = self.client.post(url)
        
        # Should return task ID for AI processing
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('task_id', response.data)
    
    def test_bulk_ai_reconciliation(self):
        """Test bulk AI reconciliation."""
        self.authenticate_user()
        
        url = reverse('transaction-run-bulk-ai-reconciliation')
        data = {
            'transaction_ids': [str(self.transaction1.id), str(self.transaction2.id)]
        }
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('task_id', response.data)
    
    def test_transaction_statistics(self):
        """Test transaction statistics endpoint."""
        self.authenticate_user()
        
        url = reverse('transaction-statistics')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_transactions', response.data)
        self.assertIn('matched_transactions', response.data)
        self.assertIn('unmatched_transactions', response.data)
    
    def test_tenant_isolation(self):
        """Test that transactions are isolated by tenant."""
        # Create another tenant and user
        other_tenant = Tenant.objects.create(
            name='Other Company',
            slug='other-company',
            email='other@example.com'
        )
        other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com',
            password='testpass123'
        )
        Membership.objects.create(
            user=other_user,
            tenant=other_tenant,
            role='admin',
            is_active=True,
            is_primary=True
        )
        
        # Create transaction for other tenant
        Transaction.objects.create(
            tenant=other_tenant,
            source='BANK',
            reference_no='OTHER-001',
            amount=Decimal('200.00'),
            currency='USD',
            txn_date=date.today(),
            status='unmatched'
        )
        
        # Authenticate as first user
        self.authenticate_user()
        
        # Should only see transactions for first tenant
        url = reverse('transaction-list')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 2)  # Only first tenant's transactions
        
        # Verify no transactions from other tenant
        transaction_refs = [t['reference_no'] for t in response.data['results']]
        self.assertNotIn('OTHER-001', transaction_refs)


class MatchResultTestCase(TestCase):
    """Test match result functionality."""
    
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
        
        self.transaction = Transaction.objects.create(
            tenant=self.tenant,
            source='BANK',
            reference_no='TXN-001',
            amount=Decimal('100.00'),
            currency='USD',
            txn_date=date.today(),
            status='unmatched'
        )
        
        self.match_result = MatchResult.objects.create(
            tenant=self.tenant,
            transaction=self.transaction,
            matched_to='INV-001',
            confidence_score=0.85,
            ai_reasoning='Amount and date match',
            status='PENDING'
        )
    
    def authenticate_user(self):
        """Authenticate user for API requests."""
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
            HTTP_X_TENANT_ID=str(self.tenant.id)
        )
    
    def test_list_match_results(self):
        """Test listing match results."""
        self.authenticate_user()
        
        url = reverse('matchresult-list')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
        self.assertEqual(response.data['results'][0]['confidence_score'], 0.85)
    
    def test_approve_match(self):
        """Test approving a match result."""
        self.authenticate_user()
        
        url = reverse('matchresult-approve', kwargs={'pk': self.match_result.id})
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.match_result.refresh_from_db()
        self.assertEqual(self.match_result.status, 'APPROVED')
    
    def test_reject_match(self):
        """Test rejecting a match result."""
        self.authenticate_user()
        
        url = reverse('matchresult-reject', kwargs={'pk': self.match_result.id})
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.match_result.refresh_from_db()
        self.assertEqual(self.match_result.status, 'REJECTED')
    
    def test_high_confidence_matches(self):
        """Test getting high confidence matches."""
        self.authenticate_user()
        
        url = reverse('matchresult-high-confidence')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)  # Our match has 0.85 confidence


class ReviewQueueTestCase(TestCase):
    """Test review queue functionality."""
    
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
        
        self.transaction = Transaction.objects.create(
            tenant=self.tenant,
            source='BANK',
            reference_no='TXN-001',
            amount=Decimal('100.00'),
            currency='USD',
            txn_date=date.today(),
            status='unmatched'
        )
        
        self.match_result = MatchResult.objects.create(
            tenant=self.tenant,
            transaction=self.transaction,
            matched_to='INV-001',
            confidence_score=0.45,  # Low confidence
            ai_reasoning='Amount matches but date is off',
            status='PENDING'
        )
        
        self.review_item = ReviewQueue.objects.create(
            tenant=self.tenant,
            match=self.match_result,
            reviewer=self.user,
            decision='PENDING'
        )
    
    def authenticate_user(self):
        """Authenticate user for API requests."""
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}',
            HTTP_X_TENANT_ID=str(self.tenant.id)
        )
    
    def test_list_review_queue(self):
        """Test listing review queue items."""
        self.authenticate_user()
        
        url = reverse('reviewqueue-list')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)
    
    def test_pending_review_items(self):
        """Test getting pending review items."""
        self.authenticate_user()
        
        url = reverse('reviewqueue-pending')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
    
    def test_high_priority_items(self):
        """Test getting high priority review items."""
        self.authenticate_user()
        
        url = reverse('reviewqueue-high-priority')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Our item should be high priority due to low confidence
        self.assertEqual(len(response.data), 1)
    
    def test_approve_review_item(self):
        """Test approving a review item."""
        self.authenticate_user()
        
        url = reverse('reviewqueue-approve', kwargs={'pk': self.review_item.id})
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.review_item.refresh_from_db()
        self.assertEqual(self.review_item.decision, 'APPROVE')
    
    def test_reject_review_item(self):
        """Test rejecting a review item."""
        self.authenticate_user()
        
        url = reverse('reviewqueue-reject', kwargs={'pk': self.review_item.id})
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.review_item.refresh_from_db()
        self.assertEqual(self.review_item.decision, 'REJECT')
    
    def test_review_statistics(self):
        """Test review queue statistics."""
        self.authenticate_user()
        
        url = reverse('reviewqueue-statistics')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_items', response.data)
        self.assertIn('pending_items', response.data)
        self.assertIn('high_priority_items', response.data)


@pytest.mark.django_db
class TransactionSerializerTestCase:
    """Test TransactionSerializer functionality."""
    
    def test_serialize_transaction(self):
        """Test serializing a transaction."""
        tenant = Tenant.objects.create(
            name='Test Company',
            slug='test-company',
            email='company@example.com'
        )
        
        transaction = Transaction.objects.create(
            tenant=tenant,
            source='BANK',
            reference_no='TXN-001',
            amount=Decimal('100.00'),
            currency='USD',
            txn_date=date.today(),
            status='unmatched'
        )
        
        serializer = TransactionSerializer(transaction)
        data = serializer.data
        
        assert data['source'] == 'BANK'
        assert data['reference_no'] == 'TXN-001'
        assert data['amount'] == '100.00'
        assert data['currency'] == 'USD'
        assert data['status'] == 'unmatched'
    
    def test_deserialize_transaction(self):
        """Test deserializing transaction data."""
        tenant = Tenant.objects.create(
            name='Test Company',
            slug='test-company',
            email='company@example.com'
        )
        
        data = {
            'source': 'INVOICE',
            'reference_no': 'INV-001',
            'amount': '150.00',
            'currency': 'USD',
            'txn_date': date.today().isoformat(),
            'status': 'unmatched'
        }
        
        serializer = TransactionSerializer(data=data)
        assert serializer.is_valid()
        
        transaction = serializer.save(tenant=tenant)
        assert transaction.source == 'INVOICE'
        assert transaction.reference_no == 'INV-001'
        assert transaction.amount == Decimal('150.00')
