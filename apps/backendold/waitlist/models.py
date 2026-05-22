from django.db import models
from django.utils import timezone
import uuid


class WaitlistEntry(models.Model):
    """Model for waitlist entries"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('invited', 'Invited'),
        ('converted', 'Converted'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    company = models.CharField(max_length=255)
    first_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100, blank=True)
    job_title = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    
    # Status and tracking
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    position = models.PositiveIntegerField(help_text="Position in waitlist")
    
    # Marketing and communication
    source = models.CharField(max_length=100, default='website', help_text="How they found us")
    referral_code = models.CharField(max_length=50, blank=True)
    notes = models.TextField(blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    confirmed_at = models.DateTimeField(blank=True, null=True)
    invited_at = models.DateTimeField(blank=True, null=True)
    
    # Additional metadata
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        ordering = ['position', 'created_at']
        verbose_name = 'Waitlist Entry'
        verbose_name_plural = 'Waitlist Entries'
    
    def __str__(self):
        return f"{self.email} - {self.company}"
    
    def save(self, *args, **kwargs):
        if not self.position:
            # Set position based on current count
            self.position = WaitlistEntry.objects.count() + 1
        super().save(*args, **kwargs)
    
    @property
    def full_name(self):
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.email.split('@')[0]
    
    @classmethod
    def get_total_count(cls):
        return cls.objects.count()
    
    @classmethod
    def get_pending_count(cls):
        return cls.objects.filter(status='pending').count()
