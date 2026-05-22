"""
Advisory signals for automatic processing.

Handles signals for advisory insights and reports processing.
"""

from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.utils import timezone
from datetime import datetime, timedelta
from .models import AdvisoryInsight, AdvisoryReport, AdvisoryTemplate


@receiver(post_save, sender=AdvisoryInsight)
def advisory_insight_post_save(sender, instance, created, **kwargs):
    """
    Handle advisory insight post-save events.
    """
    if created:
        # New insight created
        # Could trigger notifications here
        pass


@receiver(post_save, sender=AdvisoryReport)
def advisory_report_post_save(sender, instance, created, **kwargs):
    """
    Handle advisory report post-save events.
    """
    if created:
        # New report created
        # Could trigger AI generation here
        pass
    
    # Update statistics if report is completed
    if instance.status == 'COMPLETED':
        instance.calculate_statistics()


@receiver(pre_save, sender=AdvisoryInsight)
def advisory_insight_pre_save(sender, instance, **kwargs):
    """
    Handle advisory insight pre-save events.
    """
    # Set follow-up date if not provided and insight is high impact
    if (instance.impact == 'HIGH' and 
        not hasattr(instance, 'follow_up_date')):
        # No longer tracking follow-up dates in simplified model
        pass


@receiver(post_save, sender=AdvisoryTemplate)
def advisory_template_post_save(sender, instance, created, **kwargs):
    """
    Handle advisory template post-save events.
    """
    if created:
        # New template created
        # Could trigger template validation here
        pass
    
    # Ensure template variables are valid JSON
    if not isinstance(instance.variables, dict):
        instance.variables = {}
        instance.save(update_fields=['variables'])
