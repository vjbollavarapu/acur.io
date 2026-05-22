"""
Reconciliation app tests.

Tests for transaction and match result models and views.
"""

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from decimal import Decimal
from datetime import date
import uuid

from .models import Transaction, MatchResult, ReconciliationBatch
from core.models import BaseTenantModel

User = get_user_model()


class TransactionModelTest(TestCase):
    """Test Transaction model."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.tenant_id = uuid.uuid4()
    
    def test_create_transaction(self):
        """Test creating a transaction."""
        transaction = Transaction.objects.create(
            tenant_id=self.tenant_id,
            source='BANK',
            reference_no='TXN001',
            amount=Decimal('100.00'),
            currency='USD',
            txn_date=date.today(),
            created_by=self.user
        )
        
        self.assertEqual(transaction.source, 'BANK')
        self.assertEqual(transaction.reference_no, 'TXN001')
        self.assertEqual(transaction.amount, Decimal('100.00'))
        self.assertEqual(transaction.currency, 'USD')
        self.assertEqual(transaction.status, 'unmatched')
        self.assertFalse(transaction.ai_processed)
    
    def test_transaction_str(self):
        """Test transaction string representation."""
        transaction = Transaction.objects.create(
            tenant_id=self.tenant_id,
            source='BANK',
            reference_no='TXN001',
            amount=Decimal('100.00'),
            currency='USD',
            txn_date=date.today(),
            created_by=self.user
        )
        
        expected = "BANK - TXN001 - 100.00 USD"
        self.assertEqual(str(transaction), expected)
    
    def test_transaction_is_matched(self):
        """Test transaction matched status."""
        transaction = Transaction.objects.create(
            tenant_id=self.tenant_id,
            source='BANK',
            reference_no='TXN001',
            amount=Decimal('100.00'),
            currency='USD',
            txn_date=date.today(),
            status='matched',
            created_by=self.user
        )
        
        self.assertTrue(transaction.is_matched())
    
    def test_transaction_ai_processed(self):
        """Test transaction AI processed status."""
        transaction = Transaction.objects.create(
            tenant_id=self.tenant_id,
            source='BANK',
            reference_no='TXN001',
            amount=Decimal('100.00'),
            currency='USD',
            txn_date=date.today(),
            ai_processed=True,
            ai_confidence=0.85,
            created_by=self.user
        )
        
        self.assertTrue(transaction.is_ai_processed())
    
    def test_transaction_validation(self):
        """Test transaction validation."""
        # Test negative amount validation
        with self.assertRaises(ValidationError):
            transaction = Transaction(
                tenant_id=self.tenant_id,
                source='BANK',
                reference_no='TXN001',
                amount=Decimal('-100.00'),
                currency='USD',
                txn_date=date.today()
            )
            transaction.full_clean()
    
    def test_transaction_get_match_results(self):
        """Test getting match results for transaction."""
        transaction = Transaction.objects.create(
            tenant_id=self.tenant_id,
            source='BANK',
            reference_no='TXN001',
            amount=Decimal('100.00'),
            currency='USD',
            txn_date=date.today(),
            created_by=self.user
        )
        
        # Create match result
        match_result = MatchResult.objects.create(
            tenant_id=self.tenant_id,
            transaction=transaction,
            matched_to='INV001',
            confidence_score=0.85,
            ai_reasoning='Amount and date match',
            created_by=self.user
        )
        
        match_results = transaction.get_match_results()
        self.assertEqual(match_results.count(), 1)
        self.assertEqual(match_results.first(), match_result)


class MatchResultModelTest(TestCase):
    """Test MatchResult model."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.tenant_id = uuid.uuid4()
        
        self.transaction = Transaction.objects.create(
            tenant_id=self.tenant_id,
            source='BANK',
            reference_no='TXN001',
            amount=Decimal('100.00'),
            currency='USD',
            txn_date=date.today(),
            created_by=self.user
        )
    
    def test_create_match_result(self):
        """Test creating a match result."""
        match_result = MatchResult.objects.create(
            tenant_id=self.tenant_id,
            transaction=self.transaction,
            matched_to='INV001',
            confidence_score=0.85,
            ai_reasoning='Amount and date match',
            created_by=self.user
        )
        
        self.assertEqual(match_result.transaction, self.transaction)
        self.assertEqual(match_result.matched_to, 'INV001')
        self.assertEqual(match_result.confidence_score, 0.85)
        self.assertEqual(match_result.status, 'REVIEW')
    
    def test_match_result_str(self):
        """Test match result string representation."""
        match_result = MatchResult.objects.create(
            tenant_id=self.tenant_id,
            transaction=self.transaction,
            matched_to='INV001',
            confidence_score=0.85,
            ai_reasoning='Amount and date match',
            created_by=self.user
        )
        
        expected = "Match: TXN001 -> INV001 (0.85)"
        self.assertEqual(str(match_result), expected)
    
    def test_match_result_confidence_levels(self):
        """Test match result confidence levels."""
        # High confidence
        high_match = MatchResult.objects.create(
            tenant_id=self.tenant_id,
            transaction=self.transaction,
            matched_to='INV001',
            confidence_score=0.9,
            ai_reasoning='High confidence match',
            created_by=self.user
        )
        self.assertTrue(high_match.is_high_confidence())
        self.assertFalse(high_match.is_medium_confidence())
        self.assertFalse(high_match.is_low_confidence())
        
        # Medium confidence
        medium_match = MatchResult.objects.create(
            tenant_id=self.tenant_id,
            transaction=self.transaction,
            matched_to='INV002',
            confidence_score=0.6,
            ai_reasoning='Medium confidence match',
            created_by=self.user
        )
        self.assertFalse(medium_match.is_high_confidence())
        self.assertTrue(medium_match.is_medium_confidence())
        self.assertFalse(medium_match.is_low_confidence())
        
        # Low confidence
        low_match = MatchResult.objects.create(
            tenant_id=self.tenant_id,
            transaction=self.transaction,
            matched_to='INV003',
            confidence_score=0.3,
            ai_reasoning='Low confidence match',
            created_by=self.user
        )
        self.assertFalse(low_match.is_high_confidence())
        self.assertFalse(low_match.is_medium_confidence())
        self.assertTrue(low_match.is_low_confidence())
    
    def test_match_result_approve(self):
        """Test approving a match result."""
        match_result = MatchResult.objects.create(
            tenant_id=self.tenant_id,
            transaction=self.transaction,
            matched_to='INV001',
            confidence_score=0.85,
            ai_reasoning='Amount and date match',
            created_by=self.user
        )
        
        match_result.approve(user=self.user, notes='Approved by user')
        
        self.assertEqual(match_result.status, 'MATCHED')
        self.assertEqual(match_result.reviewed_by, self.user)
        self.assertEqual(match_result.review_notes, 'Approved by user')
        self.assertIsNotNone(match_result.reviewed_at)
        
        # Check transaction status is updated
        self.transaction.refresh_from_db()
        self.assertEqual(self.transaction.status, 'matched')
    
    def test_match_result_reject(self):
        """Test rejecting a match result."""
        match_result = MatchResult.objects.create(
            tenant_id=self.tenant_id,
            transaction=self.transaction,
            matched_to='INV001',
            confidence_score=0.85,
            ai_reasoning='Amount and date match',
            created_by=self.user
        )
        
        match_result.reject(user=self.user, notes='Rejected by user')
        
        self.assertEqual(match_result.status, 'REJECTED')
        self.assertEqual(match_result.reviewed_by, self.user)
        self.assertEqual(match_result.review_notes, 'Rejected by user')
        self.assertIsNotNone(match_result.reviewed_at)


class ReconciliationBatchModelTest(TestCase):
    """Test ReconciliationBatch model."""
    
    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.tenant_id = uuid.uuid4()
        
        self.batch = ReconciliationBatch.objects.create(
            tenant_id=self.tenant_id,
            name='Test Batch',
            description='Test reconciliation batch',
            created_by=self.user
        )
    
    def test_create_batch(self):
        """Test creating a reconciliation batch."""
        self.assertEqual(self.batch.name, 'Test Batch')
        self.assertEqual(self.batch.status, 'pending')
        self.assertEqual(self.batch.total_transactions, 0)
    
    def test_batch_str(self):
        """Test batch string representation."""
        expected = "Batch: Test Batch (pending)"
        self.assertEqual(str(self.batch), expected)
    
    def test_batch_is_completed(self):
        """Test batch completion status."""
        self.assertFalse(self.batch.is_completed())
        
        self.batch.status = 'completed'
        self.batch.save()
        
        self.assertTrue(self.batch.is_completed())
    
    def test_batch_is_processing(self):
        """Test batch processing status."""
        self.assertFalse(self.batch.is_processing())
        
        self.batch.status = 'processing'
        self.batch.save()
        
        self.assertTrue(self.batch.is_processing())
    
    def test_batch_calculate_statistics(self):
        """Test batch statistics calculation."""
        # Create transactions for the batch
        for i in range(5):
            Transaction.objects.create(
                tenant_id=self.tenant_id,
                source='BANK',
                reference_no=f'TXN{i:03d}',
                amount=Decimal('100.00'),
                currency='USD',
                txn_date=date.today(),
                metadata={'batch_id': str(self.batch.id)},
                created_by=self.user
            )
        
        # Create match results
        for i in range(3):
            transaction = Transaction.objects.filter(
                tenant_id=self.tenant_id,
                metadata__batch_id=str(self.batch.id)
            ).first()
            
            MatchResult.objects.create(
                tenant_id=self.tenant_id,
                transaction=transaction,
                matched_to=f'INV{i:03d}',
                confidence_score=0.8,
                ai_reasoning='Test match',
                created_by=self.user
            )
        
        # Calculate statistics
        self.batch.calculate_statistics()
        
        self.assertEqual(self.batch.total_transactions, 5)
        self.assertEqual(self.batch.matched_transactions, 3)
        self.assertEqual(self.batch.unmatched_transactions, 2)
        self.assertEqual(self.batch.ai_matches, 3)