from core.models import BaseTenantModel
from django.db import models
import uuid

class Notification(BaseTenantModel):
    LEVEL_CHOICES = [
        ('INFO', 'Info'),
        ('WARN', 'Warning'),
        ('ALERT', 'Alert'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    body = models.TextField()
    level = models.CharField(max_length=10, choices=LEVEL_CHOICES, default='INFO')
    is_read = models.BooleanField(default=False)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    recipient = models.ForeignKey(
        'accounts.User', 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        help_text="Null for broadcast notifications"
    )
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['tenant_id', 'recipient', 'is_read']),
            models.Index(fields=['tenant_id', 'level', 'created_at']),
        ]
    
    def __str__(self):
        return f"{self.title} ({self.level})"