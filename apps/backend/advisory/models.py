"""
Advisory models for AI-driven insights and recommendations.

Provides models for financial advisory services with tenant isolation.
"""

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
from datetime import datetime
import uuid

from core.models import BaseTenantModel


class AdvisoryInsight(BaseTenantModel):
    """
    Advisory insight model for AI-driven financial recommendations.
    
    Stores AI-generated insights and recommendations for various financial categories.
    """
    
    CATEGORY_CHOICES = [
        ('CASHFLOW', 'Cash Flow'),
        ('COMPLIANCE', 'Compliance'),
        ('OPS', 'Operations'),
    ]
    
    IMPACT_CHOICES = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
    ]
    
    category = models.CharField(
        max_length=64,
        choices=CATEGORY_CHOICES,
        help_text="Category of the advisory insight"
    )
    title = models.CharField(
        max_length=200,
        help_text="Title of the insight"
    )
    recommendation = models.TextField(
        help_text="AI-generated recommendation or insight"
    )
    confidence = models.FloatField(
        default=0.7,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="AI confidence score for this insight"
    )
    impact = models.CharField(
        max_length=16,
        choices=IMPACT_CHOICES,
        default='MEDIUM',
        help_text="Impact level of the insight"
    )
    meta = models.JSONField(
        default=dict,
        blank=True,
        help_text="Source pointers and metrics"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When this insight was created"
    )
    
    class Meta:
        db_table = 'advisory_insight'
        indexes = [
            models.Index(fields=['tenant_id', 'category']),
            models.Index(fields=['tenant_id', 'impact']),
            models.Index(fields=['tenant_id', 'created_at']),
            models.Index(fields=['tenant_id', 'confidence']),
        ]
        ordering = ['-created_at', '-confidence']
    
    def __str__(self):
        return f"{self.category} - {self.title} ({self.impact})"
    
    def get_absolute_url(self):
        """Get absolute URL for this insight."""
        from django.urls import reverse
        return reverse('advisory:insight-detail', kwargs={'pk': self.pk})
    
    def is_high_impact(self):
        """Check if this insight has high impact."""
        return self.impact == 'HIGH'
    
    def get_confidence_level(self):
        """Get confidence level as string."""
        if self.confidence >= 0.8:
            return 'high'
        elif self.confidence >= 0.6:
            return 'medium'
        else:
            return 'low'


class AdvisoryReport(BaseTenantModel):
    """
    Advisory report model for comprehensive financial analysis.
    
    Groups multiple insights into comprehensive reports.
    """
    
    REPORT_TYPE_CHOICES = [
        ('MONTHLY', 'Monthly'),
        ('QUARTERLY', 'Quarterly'),
        ('ANNUAL', 'Annual'),
        ('CUSTOM', 'Custom'),
    ]
    
    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('GENERATING', 'Generating'),
        ('COMPLETED', 'Completed'),
        ('PUBLISHED', 'Published'),
        ('ARCHIVED', 'Archived'),
    ]
    
    title = models.CharField(
        max_length=200,
        help_text="Title of the advisory report"
    )
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Description of the report"
    )
    report_type = models.CharField(
        max_length=15,
        choices=REPORT_TYPE_CHOICES,
        default='MONTHLY',
        help_text="Type of the report"
    )
    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default='DRAFT',
        help_text="Current status of the report"
    )
    
    # Report period
    period_start = models.DateField(
        help_text="Start date of the report period"
    )
    period_end = models.DateField(
        help_text="End date of the report period"
    )
    
    # Report statistics
    total_insights = models.PositiveIntegerField(
        default=0,
        help_text="Total number of insights in this report"
    )
    high_priority_insights = models.PositiveIntegerField(
        default=0,
        help_text="Number of high priority insights"
    )
    implemented_insights = models.PositiveIntegerField(
        default=0,
        help_text="Number of implemented insights"
    )
    total_estimated_impact = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00'),
        help_text="Total estimated impact of all insights"
    )
    
    # Report content
    executive_summary = models.TextField(
        blank=True,
        null=True,
        help_text="Executive summary of the report"
    )
    key_findings = models.JSONField(
        default=list,
        blank=True,
        help_text="Key findings from the report"
    )
    recommendations = models.JSONField(
        default=list,
        blank=True,
        help_text="Top recommendations from the report"
    )
    
    # Generation details
    generated_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="When this report was generated"
    )
    generation_time_ms = models.FloatField(
        blank=True,
        null=True,
        help_text="Time taken to generate this report"
    )
    ai_model_version = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Version of the AI model used"
    )
    
    # Review and approval
    reviewed_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='reviewed_reports',
        help_text="User who reviewed this report"
    )
    reviewed_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="When this report was reviewed"
    )
    review_notes = models.TextField(
        blank=True,
        null=True,
        help_text="Notes from the review process"
    )
    
    # Metadata
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional metadata as JSON"
    )
    
    class Meta:
        db_table = 'advisory_report'
        indexes = [
            models.Index(fields=['tenant_id', 'report_type']),
            models.Index(fields=['tenant_id', 'status']),
            models.Index(fields=['tenant_id', 'period_start']),
            models.Index(fields=['tenant_id', 'generated_at']),
        ]
        ordering = ['-period_start', '-created_at']
    
    def __str__(self):
        return f"{self.title} ({self.report_type})"
    
    def get_absolute_url(self):
        """Get absolute URL for this report."""
        from django.urls import reverse
        return reverse('advisory:report-detail', kwargs={'pk': self.pk})
    
    def get_insights(self):
        """Get all insights for this report."""
        return AdvisoryInsight.objects.filter(
            tenant_id=self.tenant_id,
            metadata__report_id=self.id
        )
    
    def calculate_statistics(self):
        """Calculate and update report statistics."""
        insights = self.get_insights()
        
        self.total_insights = insights.count()
        self.high_priority_insights = insights.filter(
            impact='HIGH'
        ).count()
        self.implemented_insights = 0  # No longer tracking implementation status
        
        # Calculate total estimated impact (no longer available)
        self.total_estimated_impact = Decimal('0.00')
        
        self.save()
    
    def is_completed(self):
        """Check if report is completed."""
        return self.status == 'COMPLETED'
    
    def is_published(self):
        """Check if report is published."""
        return self.status == 'PUBLISHED'


class AdvisoryTemplate(BaseTenantModel):
    """
    Advisory template model for reusable insight patterns.
    
    Stores templates for generating consistent insights.
    """
    
    TEMPLATE_TYPE_CHOICES = [
        ('CASHFLOW', 'Cash Flow'),
        ('TAX_OPTIMIZATION', 'Tax Optimization'),
        ('FORECAST', 'Forecast'),
        ('GENERAL', 'General'),
    ]
    
    name = models.CharField(
        max_length=100,
        help_text="Name of the template"
    )
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Description of the template"
    )
    template_type = models.CharField(
        max_length=20,
        choices=TEMPLATE_TYPE_CHOICES,
        default='GENERAL',
        help_text="Type of the template"
    )
    
    # Template content
    title_template = models.CharField(
        max_length=200,
        help_text="Template for insight title"
    )
    recommendation_template = models.TextField(
        help_text="Template for recommendation"
    )
    reasoning_template = models.TextField(
        help_text="Template for AI reasoning"
    )
    
    # Template variables
    variables = models.JSONField(
        default=dict,
        blank=True,
        help_text="Template variables and their descriptions"
    )
    
    # Template settings
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this template is active"
    )
    usage_count = models.PositiveIntegerField(
        default=0,
        help_text="Number of times this template has been used"
    )
    
    class Meta:
        db_table = 'advisory_template'
        indexes = [
            models.Index(fields=['tenant_id', 'template_type']),
            models.Index(fields=['tenant_id', 'is_active']),
        ]
        ordering = ['name']
        unique_together = ['tenant_id', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.template_type})"
    
    def get_absolute_url(self):
        """Get absolute URL for this template."""
        from django.urls import reverse
        return reverse('advisory:template-detail', kwargs={'pk': self.pk})
    
    def increment_usage(self):
        """Increment usage count."""
        self.usage_count += 1
        self.save(update_fields=['usage_count'])
    
    def is_available(self):
        """Check if template is available for use."""
        return self.is_active


class Feedback(BaseTenantModel):
    """
    User feedback model for advisory insights.
    
    Tracks user feedback on AI-generated insights to improve recommendations.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    insight = models.ForeignKey(
        AdvisoryInsight,
        on_delete=models.CASCADE,
        related_name='feedback',
        help_text="The insight this feedback is for"
    )
    helpful = models.BooleanField(
        help_text="Whether the user found this insight helpful"
    )
    notes = models.TextField(
        blank=True,
        help_text="Optional notes from the user"
    )
    acted_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='advisory_feedback',
        help_text="User who provided the feedback"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'advisory_feedback'
        verbose_name = 'Feedback'
        verbose_name_plural = 'Feedback'
        ordering = ['-created_at']
        unique_together = ['insight', 'acted_by']  # One feedback per user per insight
    
    def __str__(self):
        return f"Feedback for {self.insight.title} by {self.acted_by.email}"


class AdvisoryRetrainLog(BaseTenantModel):
    """
    Model for tracking AI model retraining events.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    retrain_type = models.CharField(
        max_length=50,
        default='monthly',
        help_text="Type of retraining (monthly, manual, etc.)"
    )
    status = models.CharField(
        max_length=20,
        choices=[
            ('started', 'Started'),
            ('completed', 'Completed'),
            ('failed', 'Failed'),
        ],
        default='started',
        help_text="Status of the retraining process"
    )
    feedback_count = models.PositiveIntegerField(
        default=0,
        help_text="Number of feedback entries used for retraining"
    )
    helpful_ratio = models.FloatField(
        null=True,
        blank=True,
        help_text="Overall helpful ratio before retraining"
    )
    new_helpful_ratio = models.FloatField(
        null=True,
        blank=True,
        help_text="Overall helpful ratio after retraining"
    )
    parameters_updated = models.JSONField(
        default=dict,
        blank=True,
        help_text="Parameters that were updated during retraining"
    )
    error_message = models.TextField(
        blank=True,
        help_text="Error message if retraining failed"
    )
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'advisory_retrain_log'
        verbose_name = 'Retrain Log'
        verbose_name_plural = 'Retrain Logs'
        ordering = ['-started_at']
    
    def __str__(self):
        return f"Retrain {self.retrain_type} - {self.status} ({self.started_at})"