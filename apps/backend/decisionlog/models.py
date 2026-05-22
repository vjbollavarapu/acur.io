"""
Decision Log models for tracking user actions on advisory insights.

Provides models for logging decisions made based on AI-generated insights.
"""

from core.models import BaseTenantModel
from django.db import models
import uuid


class DecisionLog(BaseTenantModel):
    """
    Model for tracking decisions made by users based on advisory insights.
    
    Records what action was taken, by whom, and the result of that action.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    insight_id = models.UUIDField(null=True, blank=True, help_text="ID of the advisory insight that triggered this decision")
    category = models.CharField(max_length=50, help_text="Category of the insight (Cashflow, Compliance, Ops)")
    action_taken = models.CharField(max_length=100, help_text="Description of the action taken")
    result = models.TextField(blank=True, help_text="Result or outcome of the action")
    acted_by = models.ForeignKey(
        'accounts.User', 
        null=True, 
        on_delete=models.SET_NULL,
        related_name='decision_logs',
        help_text="User who took the action"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'decisionlog_decisionlog'
        verbose_name = 'Decision Log'
        verbose_name_plural = 'Decision Logs'
        ordering = ['-created_at']

    def __str__(self):
        return f"Decision by {self.acted_by} on {self.category} - {self.action_taken}"