"""
Compliance signals for automatic processing.

Handles signals for tax rules and filings processing.
"""

from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.utils import timezone
from datetime import date
from .models import TaxRule, TaxFiling, TaxCategory


@receiver(post_save, sender=TaxRule)
def tax_rule_post_save(sender, instance, created, **kwargs):
    """
    Handle tax rule post-save events.
    """
    if created:
        # New tax rule created
        # Could trigger AI categorization here
        pass
    
    # Update last_updated timestamp only if not already updated
    if not hasattr(instance, '_last_updated_set'):
        instance.last_updated = timezone.now()
        instance._last_updated_set = True
        # Use update() to avoid triggering signals again
        TaxRule.objects.filter(pk=instance.pk).update(last_updated=instance.last_updated)


@receiver(post_save, sender=TaxFiling)
def tax_filing_post_save(sender, instance, created, **kwargs):
    """
    Handle tax filing post-save events.
    """
    if created:
        # New tax filing created - trigger AI classification
        try:
            from .tasks import run_classification_task
            # Trigger classification task asynchronously
            run_classification_task.delay(
                tenant_id=str(instance.tenant_id),
                tax_filing_id=str(instance.id)
            )
        except Exception as e:
            # Log error but don't fail the save
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Failed to trigger classification task for tax filing {instance.id}: {str(e)}")
    
    # Update AI processing status if needed
    if instance.filing_status == 'submitted' and not instance.ai_processed:
        # Mark for AI processing
        instance.ai_processed = True
        instance.save(update_fields=['ai_processed'])


@receiver(pre_save, sender=TaxFiling)
def tax_filing_pre_save(sender, instance, **kwargs):
    """
    Handle tax filing pre-save events.
    """
    # Set submitted_at timestamp when status changes to submitted
    if instance.pk:
        try:
            old_instance = TaxFiling.objects.get(pk=instance.pk)
            if (old_instance.filing_status != 'submitted' and 
                instance.filing_status == 'submitted' and 
                not instance.submitted_at):
                instance.submitted_at = timezone.now()
        except TaxFiling.DoesNotExist:
            pass


@receiver(post_save, sender=TaxCategory)
def tax_category_post_save(sender, instance, created, **kwargs):
    """
    Handle tax category post-save events.
    """
    if created:
        # New tax category created
        # Could trigger AI model updates here
        pass
    
    # Update parent category if needed
    if instance.parent_category:
        # Ensure parent category is active
        if not instance.parent_category.is_active:
            instance.parent_category.is_active = True
            instance.parent_category.save(update_fields=['is_active'])
