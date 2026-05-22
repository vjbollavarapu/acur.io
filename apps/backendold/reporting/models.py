from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
import json

User = get_user_model()

class ReportTemplate(models.Model):
    """Template for generating reports"""
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    report_type = models.CharField(max_length=50, choices=[
        ('tax_health', 'Tax Health Score'),
        ('reconciliation_completeness', 'Reconciliation Completeness'),
        ('compliance_anomalies', 'Compliance Anomalies'),
        ('financial_summary', 'Financial Summary'),
        ('custom', 'Custom Report'),
    ])
    template_config = models.JSONField(default=dict, help_text="Report configuration and settings")
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reporting_created_templates')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'reporting_report_templates'

    def __str__(self):
        return self.name

class ScheduledReport(models.Model):
    """Scheduled report configurations"""
    FREQUENCY_CHOICES = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
        ('yearly', 'Yearly'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    template = models.ForeignKey(ReportTemplate, on_delete=models.CASCADE, related_name='scheduled_reports')
    frequency = models.CharField(max_length=20, choices=FREQUENCY_CHOICES)
    day_of_week = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(0), MaxValueValidator(6)])  # 0=Monday, 6=Sunday
    day_of_month = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(1), MaxValueValidator(31)])
    time_of_day = models.TimeField(default='09:00:00')
    next_run_at = models.DateTimeField(blank=True, null=True)
    last_run_at = models.DateTimeField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    recipients = models.JSONField(default=list, help_text="List of email addresses to receive the report")
    report_config = models.JSONField(default=dict, help_text="Additional configuration for scheduled reports")
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reporting_created_scheduled_reports')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'reporting_scheduled_reports'

    def save(self, *args, **kwargs):
        if not self.next_run_at:
            self.next_run_at = self.calculate_next_run()
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.name} ({self.frequency})"

    def calculate_next_run(self):
        """Calculate the next run time based on frequency"""
        now = timezone.now()
        
        if self.frequency == 'daily':
            next_run = now.replace(hour=self.time_of_day.hour, minute=self.time_of_day.minute, second=0, microsecond=0)
            if next_run <= now:
                next_run += timezone.timedelta(days=1)
        
        elif self.frequency == 'weekly':
            days_ahead = self.day_of_week - now.weekday()
            if days_ahead <= 0:  # Target day already happened this week
                days_ahead += 7
            next_run = now.replace(hour=self.time_of_day.hour, minute=self.time_of_day.minute, second=0, microsecond=0)
            next_run += timezone.timedelta(days=days_ahead)
        
        elif self.frequency == 'monthly':
            try:
                next_run = now.replace(day=self.day_of_month, hour=self.time_of_day.hour, minute=self.time_of_day.minute, second=0, microsecond=0)
                if next_run <= now:
                    # Move to next month
                    if now.month == 12:
                        next_run = next_run.replace(year=now.year + 1, month=1)
                    else:
                        next_run = next_run.replace(month=now.month + 1)
            except ValueError:
                # Handle months with fewer days
                next_run = now.replace(day=1, hour=self.time_of_day.hour, minute=self.time_of_day.minute, second=0, microsecond=0)
                if now.month == 12:
                    next_run = next_run.replace(year=now.year + 1, month=1)
                else:
                    next_run = next_run.replace(month=now.month + 1)
        
        elif self.frequency == 'quarterly':
            # Run on the first day of each quarter
            quarter = (now.month - 1) // 3 + 1
            next_quarter_month = quarter * 3 - 2
            next_run = now.replace(month=next_quarter_month, day=1, hour=self.time_of_day.hour, minute=self.time_of_day.minute, second=0, microsecond=0)
            if next_run <= now:
                if next_quarter_month == 10:  # Q4 -> Q1 next year
                    next_run = next_run.replace(year=now.year + 1, month=1)
                else:
                    next_run = next_run.replace(month=next_quarter_month + 3)
        
        elif self.frequency == 'yearly':
            next_run = now.replace(month=1, day=1, hour=self.time_of_day.hour, minute=self.time_of_day.minute, second=0, microsecond=0)
            if next_run <= now:
                next_run = next_run.replace(year=now.year + 1)
        
        return next_run

class GeneratedReport(models.Model):
    """Generated report instances"""
    STATUS_CHOICES = [
        ('generating', 'Generating'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    template = models.ForeignKey(ReportTemplate, on_delete=models.CASCADE, related_name='generated_reports')
    scheduled_report = models.ForeignKey(ScheduledReport, on_delete=models.SET_NULL, null=True, blank=True, related_name='generated_reports')
    report_type = models.CharField(max_length=50)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='generating')
    generated_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reporting_generated_reports')
    generated_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    report_data = models.JSONField(default=dict, help_text="Generated report data")
    report_metadata = models.JSONField(default=dict, help_text="Report metadata and configuration")
    file_path = models.CharField(max_length=500, blank=True, help_text="Path to generated report file")
    file_size = models.BigIntegerField(blank=True, null=True, help_text="File size in bytes")
    error_message = models.TextField(blank=True, help_text="Error message if generation failed")
    is_archived = models.BooleanField(default=False)
    archived_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = 'reporting_generated_reports'
        ordering = ['-generated_at']

    def __str__(self):
        return f"{self.title} - {self.generated_at.strftime('%Y-%m-%d %H:%M')}"

    @property
    def duration(self):
        """Calculate report generation duration"""
        if self.completed_at and self.generated_at:
            return self.completed_at - self.generated_at
        return None

class ReportExport(models.Model):
    """Report export records"""
    FORMAT_CHOICES = [
        ('pdf', 'PDF'),
        ('excel', 'Excel'),
        ('json', 'JSON'),
        ('csv', 'CSV'),
    ]

    generated_report = models.ForeignKey(GeneratedReport, on_delete=models.CASCADE, related_name='exports')
    export_format = models.CharField(max_length=10, choices=FORMAT_CHOICES)
    file_path = models.CharField(max_length=500)
    file_size = models.BigIntegerField(blank=True, null=True)
    exported_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reporting_exports')
    exported_at = models.DateTimeField(auto_now_add=True)
    download_count = models.PositiveIntegerField(default=0)
    last_downloaded_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = 'reporting_report_exports'

    def __str__(self):
        return f"{self.generated_report.title} - {self.export_format.upper()}"

class AIReportMetrics(models.Model):
    """AI-driven report metrics and scores"""
    generated_report = models.OneToOneField(GeneratedReport, on_delete=models.CASCADE, related_name='ai_metrics')
    
    # Tax Health Score
    tax_health_score = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)], blank=True, null=True)
    tax_health_factors = models.JSONField(default=list, help_text="Factors affecting tax health score")
    tax_health_recommendations = models.JSONField(default=list, help_text="AI recommendations for tax health")
    
    # Reconciliation Completeness
    reconciliation_completeness_percentage = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)], blank=True, null=True)
    total_transactions = models.PositiveIntegerField(blank=True, null=True)
    matched_transactions = models.PositiveIntegerField(blank=True, null=True)
    unmatched_transactions = models.PositiveIntegerField(blank=True, null=True)
    reconciliation_anomalies = models.JSONField(default=list, help_text="List of reconciliation anomalies")
    
    # Compliance Anomalies
    compliance_anomalies_count = models.PositiveIntegerField(default=0)
    compliance_anomalies = models.JSONField(default=list, help_text="List of compliance anomalies")
    compliance_risk_score = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)], blank=True, null=True)
    compliance_recommendations = models.JSONField(default=list, help_text="AI recommendations for compliance")
    
    # Overall AI Analysis
    overall_health_score = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(100)], blank=True, null=True)
    ai_insights = models.JSONField(default=list, help_text="AI-generated insights and observations")
    risk_factors = models.JSONField(default=list, help_text="Identified risk factors")
    improvement_suggestions = models.JSONField(default=list, help_text="AI suggestions for improvement")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'reporting_ai_report_metrics'

    def __str__(self):
        return f"AI Metrics for {self.generated_report.title}"

class ReportSubscription(models.Model):
    """User subscriptions to scheduled reports"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reporting_subscriptions')
    scheduled_report = models.ForeignKey(ScheduledReport, on_delete=models.CASCADE, related_name='subscriptions')
    is_active = models.BooleanField(default=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)
    unsubscribed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = 'reporting_report_subscriptions'
        unique_together = ['user', 'scheduled_report']

    def __str__(self):
        return f"{self.user.email} - {self.scheduled_report.name}"

class ReportDeliveryLog(models.Model):
    """Log of report deliveries"""
    STATUS_CHOICES = [
        ('sent', 'Sent'),
        ('failed', 'Failed'),
        ('bounced', 'Bounced'),
    ]

    generated_report = models.ForeignKey(GeneratedReport, on_delete=models.CASCADE, related_name='delivery_logs')
    recipient_email = models.EmailField()
    delivery_method = models.CharField(max_length=20, choices=[
        ('email', 'Email'),
        ('webhook', 'Webhook'),
        ('download', 'Download'),
    ])
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    sent_at = models.DateTimeField(auto_now_add=True)
    error_message = models.TextField(blank=True)
    retry_count = models.PositiveIntegerField(default=0)

    class Meta:
        db_table = 'reporting_report_delivery_logs'

    def __str__(self):
        return f"{self.generated_report.title} -> {self.recipient_email} ({self.status})"