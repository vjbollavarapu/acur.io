"""
Test reconciliation tasks functionality.

Tests the async reconciliation tasks for transaction processing.
"""

import pytest
from unittest.mock import Mock, patch
from decimal import Decimal
from datetime import date

from reconciliation.tasks import run_reconciliation_task, run_batch_reconciliation_task, cleanup_old_reconciliation_data
from reconciliation.models import Transaction, ReconciliationBatch, MatchResult
from accounts.models import Tenant, User, Membership


@pytest.mark.django_db
class TestReconciliationTasks:
    """Test cases for reconciliation tasks."""
    
    def test_run_reconciliation_task_no_transactions(self, tenant_a):
        """Test reconciliation task with no unmatched transactions."""
        result = run_reconciliation_task(str(tenant_a.id))
        
        assert result['status'] == 'success'
        assert result['processed_count'] == 0
        assert 'No unmatched transactions' in result['message']
    
    def test_run_reconciliation_task_with_transactions(self, tenant_a):
        """Test reconciliation task with unmatched transactions."""
        # Create unmatched transactions
        Transaction.objects.create(
            tenant_id=tenant_a.id,
            source="BANK",
            reference_no="TXN-001",
            amount=Decimal("1000.00"),
            currency="USD",
            txn_date=date.today(),
            status="unmatched"
        )
        
        Transaction.objects.create(
            tenant_id=tenant_a.id,
            source="INVOICE",
            reference_no="TXN-002",
            amount=Decimal("1500.00"),
            currency="USD",
            txn_date=date.today(),
            status="unmatched"
        )
        
        # Mock the AI client
        with patch('reconciliation.tasks.reconcile_transactions') as mock_reconcile:
            mock_reconcile.return_value = {
                'matches': [
                    {
                        'transaction_id': str(Transaction.objects.first().id),
                        'matched_transaction_id': str(Transaction.objects.last().id),
                        'confidence_score': 0.95,
                        'reasoning': 'High confidence match'
                    }
                ]
            }
            
            result = run_reconciliation_task(str(tenant_a.id))
            
            assert result['status'] == 'success'
            assert result['processed_count'] == 1
            assert result['total_transactions'] == 2
    
    def test_run_reconciliation_task_error_handling(self, tenant_a):
        """Test reconciliation task error handling."""
        # Mock the AI client to raise an exception
        with patch('reconciliation.tasks.reconcile_transactions') as mock_reconcile:
            mock_reconcile.side_effect = Exception("AI service unavailable")
            
            result = run_reconciliation_task(str(tenant_a.id))
            
            assert result['status'] == 'error'
            assert 'AI service unavailable' in result['message']
            assert result['processed_count'] == 0
    
    def test_run_batch_reconciliation_task(self, tenant_a):
        """Test batch reconciliation task."""
        # Create a batch
        batch = ReconciliationBatch.objects.create(
            tenant_id=tenant_a.id,
            name="Test Batch",
            status="pending"
        )
        
        # Create transactions in the batch
        Transaction.objects.create(
            tenant_id=tenant_a.id,
            source="BANK",
            reference_no="TXN-BATCH-001",
            amount=Decimal("1000.00"),
            currency="USD",
            txn_date=date.today(),
            status="unmatched",
            reconciliation_batch=batch
        )
        
        # Mock the AI client
        with patch('reconciliation.tasks.reconcile_transactions') as mock_reconcile:
            mock_reconcile.return_value = {
                'matches': [
                    {
                        'transaction_id': str(Transaction.objects.first().id),
                        'matched_transaction_id': 'matched-txn-001',
                        'confidence_score': 0.88,
                        'reasoning': 'Batch match found'
                    }
                ]
            }
            
            result = run_batch_reconciliation_task(str(tenant_a.id), str(batch.id))
            
            assert result['status'] == 'success'
            assert result['processed_count'] == 1
            assert result['total_transactions'] == 1
            
            # Verify batch status was updated
            batch.refresh_from_db()
            assert batch.status == 'completed'
    
    def test_cleanup_old_reconciliation_data(self, tenant_a):
        """Test cleanup of old reconciliation data."""
        # Create old match results
        old_transaction = Transaction.objects.create(
            tenant_id=tenant_a.id,
            source="BANK",
            reference_no="TXN-OLD-001",
            amount=Decimal("1000.00"),
            currency="USD",
            txn_date=date.today(),
            status="matched"
        )
        
        old_match = MatchResult.objects.create(
            tenant_id=tenant_a.id,
            transaction=old_transaction,
            matched_to="old-match-001",
            confidence_score=0.95,
            ai_reasoning="Old match",
            status="MATCHED"
        )
        
        # Create old batch
        old_batch = ReconciliationBatch.objects.create(
            tenant_id=tenant_a.id,
            name="Old Batch",
            status="completed"
        )
        
        # Mock the datetime to make them old
        with patch('reconciliation.tasks.timezone.now') as mock_now:
            from datetime import timedelta
            mock_now.return_value = old_match.created_at + timedelta(days=31)
            
            result = cleanup_old_reconciliation_data(str(tenant_a.id), days_old=30)
            
            assert result['status'] == 'success'
            assert result['matches_removed'] == 1
            assert result['batches_removed'] == 1
    
    def test_reconciliation_task_with_ai_integration(self, tenant_a):
        """Test reconciliation task with AI integration."""
        # Create transactions
        txn1 = Transaction.objects.create(
            tenant_id=tenant_a.id,
            source="BANK",
            reference_no="TXN-AI-001",
            amount=Decimal("1000.00"),
            currency="USD",
            txn_date=date.today(),
            status="unmatched"
        )
        
        txn2 = Transaction.objects.create(
            tenant_id=tenant_a.id,
            source="INVOICE",
            reference_no="TXN-AI-002",
            amount=Decimal("1000.00"),
            currency="USD",
            txn_date=date.today(),
            status="unmatched"
        )
        
        # Mock AI client with realistic response
        with patch('reconciliation.tasks.reconcile_transactions') as mock_reconcile:
            mock_reconcile.return_value = {
                'matches': [
                    {
                        'transaction_id': str(txn1.id),
                        'matched_transaction_id': str(txn2.id),
                        'confidence_score': 0.95,
                        'reasoning': 'Amount and date match with high confidence'
                    }
                ],
                'unmatched': [
                    {
                        'transaction_id': str(txn2.id),
                        'reason': 'No suitable match found'
                    }
                ]
            }
            
            result = run_reconciliation_task(str(tenant_a.id))
            
            assert result['status'] == 'success'
            assert result['processed_count'] == 1
            
            # Verify transaction was updated
            txn1.refresh_from_db()
            assert txn1.status == 'matched'
            
            # Verify match result was created
            match_result = MatchResult.objects.filter(transaction=txn1).first()
            assert match_result is not None
            assert match_result.confidence_score == 0.95
            assert match_result.status == 'MATCHED'
    
    def test_reconciliation_task_performance(self, tenant_a):
        """Test reconciliation task performance with multiple transactions."""
        # Create multiple transactions
        transactions = []
        for i in range(10):
            txn = Transaction.objects.create(
                tenant_id=tenant_a.id,
                source="BANK",
                reference_no=f"TXN-PERF-{i+1:03d}",
                amount=Decimal(f"{1000 + i * 100}.00"),
                currency="USD",
                txn_date=date.today(),
                status="unmatched"
            )
            transactions.append(txn)
        
        # Mock AI client
        with patch('reconciliation.tasks.reconcile_transactions') as mock_reconcile:
            mock_reconcile.return_value = {
                'matches': [
                    {
                        'transaction_id': str(transactions[i].id),
                        'matched_transaction_id': f'match-{i}',
                        'confidence_score': 0.9,
                        'reasoning': f'Match {i+1}'
                    }
                    for i in range(5)  # Match first 5 transactions
                ]
            }
            
            result = run_reconciliation_task(str(tenant_a.id))
            
            assert result['status'] == 'success'
            assert result['processed_count'] == 5
            assert result['total_transactions'] == 10
