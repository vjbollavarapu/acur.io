from core.models import BaseTenantModel
from django.db import models
import uuid


class OverdueInvoice(BaseTenantModel):
    invoice_no = models.CharField(max_length=128)
    customer = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    due_date = models.DateField()
    days_overdue = models.IntegerField(default=0)
    status = models.CharField(max_length=32, default="pending")  # pending, reminded, escalated, resolved

    class Meta:
        db_table = 'creditcontrol_overdueinvoice'
        verbose_name = 'Overdue Invoice'
        verbose_name_plural = 'Overdue Invoices'
        ordering = ['-days_overdue', '-due_date']

    def __str__(self):
        return f"{self.invoice_no} - {self.customer} (${self.amount})"

    def save(self, *args, **kwargs):
        # Calculate days overdue
        from django.utils import timezone
        if self.due_date:
            today = timezone.now().date()
            self.days_overdue = max(0, (today - self.due_date).days)
        super().save(*args, **kwargs)


class CreditAction(BaseTenantModel):
    ACTION_TYPE_CHOICES = [
        ('REMINDER', 'Reminder'),
        ('ESCALATION', 'Escalation'),
        ('NOTE', 'Note'),
    ]

    action_type = models.CharField(max_length=50, choices=ACTION_TYPE_CHOICES)
    invoice = models.ForeignKey(OverdueInvoice, on_delete=models.CASCADE, related_name="actions")
    executed_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'creditcontrol_creditaction'
        verbose_name = 'Credit Action'
        verbose_name_plural = 'Credit Actions'
        ordering = ['-executed_at']

    def __str__(self):
        return f"{self.get_action_type_display()} - {self.invoice.invoice_no} ({self.executed_at.strftime('%Y-%m-%d %H:%M')})"