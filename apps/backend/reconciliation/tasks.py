"""
Reconciliation tasks for async processing.

Handles background tasks for transaction reconciliation using AI.
"""

import asyncio
from celery import shared_task
from django.conf import settings
from django.utils import timezone
from decimal import Decimal
import logging

logger = logging.getLogger(__name__)


@shared_task
def run_reconciliation_task(tenant_id):
    """
    Run reconciliation task for a specific tenant.
    
    Args:
        tenant_id (str): UUID of the tenant to process
        
    Returns:
        dict: Task result with status and processed count
    """
    try:
        from .models import Transaction
        from core.services.ai_client import reconcile_transactions
        
        logger.info(f"Starting reconciliation task for tenant {tenant_id}")
        
        # Get all unmatched transactions for the tenant
        txns = list(Transaction.objects.filter(
            tenant_id=tenant_id,
            status='unmatched'
        ).values())
        
        if not txns:
            logger.info(f"No unmatched transactions found for tenant {tenant_id}")
            return {
                'status': 'success',
                'message': 'No unmatched transactions to process',
                'processed_count': 0
            }
        
        logger.info(f"Found {len(txns)} unmatched transactions for tenant {tenant_id}")
        
        # Run AI reconciliation
        result = asyncio.run(reconcile_transactions({"transactions": txns}))
        
        # Process results and update transactions
        processed_count = 0
        if result and 'matches' in result:
            for match in result['matches']:
                try:
                    # Update transaction status
                    transaction = Transaction.objects.get(
                        id=match.get('transaction_id'),
                        tenant_id=tenant_id
                    )
                    transaction.status = 'matched'
                    transaction.save(update_fields=['status'])
                    processed_count += 1
                    
                    # Create match result record
                    from .models import MatchResult
                    MatchResult.objects.create(
                        tenant_id=tenant_id,
                        transaction=transaction,
                        matched_to=match.get('matched_transaction_id'),
                        confidence_score=match.get('confidence_score', 0.0),
                        ai_reasoning=match.get('reasoning', ''),
                        status='MATCHED'
                    )
                    
                except Transaction.DoesNotExist:
                    logger.warning(f"Transaction {match.get('transaction_id')} not found")
                    continue
        
        logger.info(f"Reconciliation completed for tenant {tenant_id}. Processed {processed_count} transactions.")
        
        return {
            'status': 'success',
            'message': f'Reconciliation completed for tenant {tenant_id}',
            'processed_count': processed_count,
            'total_transactions': len(txns)
        }
        
    except Exception as e:
        logger.error(f"Reconciliation task failed for tenant {tenant_id}: {str(e)}")
        return {
            'status': 'error',
            'message': f'Reconciliation failed: {str(e)}',
            'processed_count': 0
        }


@shared_task
def run_batch_reconciliation_task(tenant_id, batch_id):
    """
    Run reconciliation task for a specific batch.
    
    Args:
        tenant_id (str): UUID of the tenant
        batch_id (str): UUID of the reconciliation batch
        
    Returns:
        dict: Task result with status and processed count
    """
    try:
        from .models import ReconciliationBatch, Transaction
        from core.services.ai_client import reconcile_transactions
        
        logger.info(f"Starting batch reconciliation for tenant {tenant_id}, batch {batch_id}")
        
        # Get the batch
        batch = ReconciliationBatch.objects.get(
            id=batch_id,
            tenant_id=tenant_id
        )
        
        # Get transactions in the batch
        txns = list(Transaction.objects.filter(
            tenant_id=tenant_id,
            reconciliation_batch=batch
        ).values())
        
        if not txns:
            logger.info(f"No transactions found in batch {batch_id}")
            return {
                'status': 'success',
                'message': 'No transactions in batch to process',
                'processed_count': 0
            }
        
        # Update batch status
        batch.status = 'processing'
        batch.save(update_fields=['status'])
        
        # Run AI reconciliation
        result = asyncio.run(reconcile_transactions({"transactions": txns}))
        
        # Process results
        processed_count = 0
        if result and 'matches' in result:
            for match in result['matches']:
                try:
                    transaction = Transaction.objects.get(
                        id=match.get('transaction_id'),
                        tenant_id=tenant_id
                    )
                    transaction.status = 'matched'
                    transaction.save(update_fields=['status'])
                    processed_count += 1
                    
                except Transaction.DoesNotExist:
                    logger.warning(f"Transaction {match.get('transaction_id')} not found")
                    continue
        
        # Update batch status
        batch.status = 'completed'
        batch.processed_at = timezone.now()
        batch.save(update_fields=['status', 'processed_at'])
        
        logger.info(f"Batch reconciliation completed for tenant {tenant_id}, batch {batch_id}")
        
        return {
            'status': 'success',
            'message': f'Batch reconciliation completed for batch {batch_id}',
            'processed_count': processed_count,
            'total_transactions': len(txns)
        }
        
    except Exception as e:
        logger.error(f"Batch reconciliation task failed for tenant {tenant_id}, batch {batch_id}: {str(e)}")
        
        # Update batch status to failed
        try:
            batch = ReconciliationBatch.objects.get(
                id=batch_id,
                tenant_id=tenant_id
            )
            batch.status = 'failed'
            batch.save(update_fields=['status'])
        except:
            pass
        
        return {
            'status': 'error',
            'message': f'Batch reconciliation failed: {str(e)}',
            'processed_count': 0
        }


@shared_task
def cleanup_old_reconciliation_data(tenant_id, days_old=30):
    """
    Clean up old reconciliation data for a tenant.
    
    Args:
        tenant_id (str): UUID of the tenant
        days_old (int): Number of days old data to clean up
        
    Returns:
        dict: Task result with cleanup statistics
    """
    try:
        from .models import MatchResult, ReconciliationBatch
        from django.utils import timezone
        from datetime import timedelta
        
        cutoff_date = timezone.now() - timedelta(days=days_old)
        
        # Clean up old match results
        old_matches = MatchResult.objects.filter(
            tenant_id=tenant_id,
            created_at__lt=cutoff_date
        )
        matches_count = old_matches.count()
        old_matches.delete()
        
        # Clean up old completed batches
        old_batches = ReconciliationBatch.objects.filter(
            tenant_id=tenant_id,
            status='completed',
            created_at__lt=cutoff_date
        )
        batches_count = old_batches.count()
        old_batches.delete()
        
        logger.info(f"Cleanup completed for tenant {tenant_id}. Removed {matches_count} match results and {batches_count} batches.")
        
        return {
            'status': 'success',
            'message': f'Cleanup completed for tenant {tenant_id}',
            'matches_removed': matches_count,
            'batches_removed': batches_count
        }
        
    except Exception as e:
        logger.error(f"Cleanup task failed for tenant {tenant_id}: {str(e)}")
        return {
            'status': 'error',
            'message': f'Cleanup failed: {str(e)}',
            'matches_removed': 0,
            'batches_removed': 0
        }
