"""
Reconciliation signals for automatic processing.

Handles signals for transaction and match result processing.
"""

from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.utils import timezone
from .models import Transaction, MatchResult, ReconciliationBatch


@receiver(post_save, sender=Transaction)
def transaction_post_save(sender, instance, created, **kwargs):
    """
    Handle transaction post-save events.
    """
    if created:
        # New transaction created
        # Could trigger AI processing here
        pass
    
    # Update batch statistics if transaction is part of a batch
    if instance.metadata and 'batch_id' in instance.metadata:
        try:
            batch = ReconciliationBatch.objects.get(
                id=instance.metadata['batch_id'],
                tenant_id=instance.tenant_id
            )
            batch.calculate_statistics()
        except ReconciliationBatch.DoesNotExist:
            pass


@receiver(post_save, sender=MatchResult)
def match_result_post_save(sender, instance, created, **kwargs):
    """
    Handle match result post-save events.
    """
    if created:
        # New match result created
        # Update transaction status if high confidence
        if instance.confidence_score >= 0.8 and instance.status == 'MATCHED':
            instance.transaction.status = 'matched'
            instance.transaction.save(update_fields=['status'])
    
    # Update batch statistics if match result is part of a batch
    if instance.transaction.metadata and 'batch_id' in instance.transaction.metadata:
        try:
            batch = ReconciliationBatch.objects.get(
                id=instance.transaction.metadata['batch_id'],
                tenant_id=instance.tenant_id
            )
            batch.calculate_statistics()
        except ReconciliationBatch.DoesNotExist:
            pass


@receiver(pre_save, sender=ReconciliationBatch)
def batch_pre_save(sender, instance, **kwargs):
    """
    Handle batch pre-save events.
    """
    # Set processing time if batch is being completed
    if instance.status == 'completed' and instance.started_at and not instance.completed_at:
        instance.completed_at = timezone.now()
        if instance.started_at:
            instance.processing_time = instance.completed_at - instance.started_at
