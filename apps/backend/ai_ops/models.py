from django.db import models
from django.contrib.auth import get_user_model
from core.models import BaseTenantModel

User = get_user_model()


class AIModel(BaseTenantModel):
    """AI Model for tracking and managing AI models"""
    name = models.CharField(max_length=200, help_text="Name of the AI model")
    version = models.CharField(max_length=50, help_text="Model version")
    description = models.TextField(blank=True, help_text="Model description")
    status = models.CharField(
        max_length=20,
        choices=[
            ('active', 'Active'),
            ('training', 'Training'),
            ('inactive', 'Inactive'),
            ('deprecated', 'Deprecated'),
        ],
        default='inactive',
        help_text="Current status of the model"
    )
    accuracy = models.FloatField(
        null=True, 
        blank=True, 
        help_text="Model accuracy percentage"
    )
    last_trained = models.DateTimeField(
        null=True, 
        blank=True, 
        help_text="Last training date"
    )
    predictions_count = models.PositiveIntegerField(
        default=0, 
        help_text="Total number of predictions made"
    )
    model_type = models.CharField(
        max_length=50,
        choices=[
            ('tax_advisor', 'Tax Advisor'),
            ('compliance_checker', 'Compliance Checker'),
            ('expense_classifier', 'Expense Classifier'),
            ('risk_analyzer', 'Risk Analyzer'),
        ],
        help_text="Type of AI model"
    )
    configuration = models.JSONField(
        default=dict, 
        blank=True, 
        help_text="Model configuration parameters"
    )
    
    class Meta:
        db_table = 'ai_ops_models'
        verbose_name = 'AI Model'
        verbose_name_plural = 'AI Models'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} v{self.version}"


class AIFeedback(BaseTenantModel):
    """AI Feedback for collecting user feedback on AI predictions"""
    model = models.ForeignKey(
        AIModel, 
        on_delete=models.CASCADE, 
        related_name='feedbacks',
        help_text="Associated AI model"
    )
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='ai_feedbacks',
        help_text="User who provided feedback"
    )
    rating = models.PositiveIntegerField(
        choices=[(i, i) for i in range(1, 6)],
        help_text="User rating from 1 to 5 stars"
    )
    comment = models.TextField(
        blank=True, 
        help_text="User comment or feedback"
    )
    category = models.CharField(
        max_length=20,
        choices=[
            ('positive', 'Positive'),
            ('negative', 'Negative'),
            ('neutral', 'Neutral'),
        ],
        help_text="Feedback category"
    )
    prediction_id = models.CharField(
        max_length=100, 
        blank=True, 
        help_text="ID of the prediction being rated"
    )
    context = models.JSONField(
        default=dict, 
        blank=True, 
        help_text="Additional context about the feedback"
    )
    is_resolved = models.BooleanField(
        default=False, 
        help_text="Whether the feedback has been addressed"
    )
    resolution_notes = models.TextField(
        blank=True, 
        help_text="Notes on how the feedback was resolved"
    )
    
    class Meta:
        db_table = 'ai_ops_feedback'
        verbose_name = 'AI Feedback'
        verbose_name_plural = 'AI Feedback'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Feedback for {self.model.name} by {self.user.email}"


class AIModelPerformance(BaseTenantModel):
    """AI Model Performance metrics"""
    model = models.ForeignKey(
        AIModel, 
        on_delete=models.CASCADE, 
        related_name='performance_metrics',
        help_text="Associated AI model"
    )
    metric_name = models.CharField(
        max_length=100, 
        help_text="Name of the performance metric"
    )
    metric_value = models.FloatField(
        help_text="Value of the performance metric"
    )
    metric_type = models.CharField(
        max_length=50,
        choices=[
            ('accuracy', 'Accuracy'),
            ('precision', 'Precision'),
            ('recall', 'Recall'),
            ('f1_score', 'F1 Score'),
            ('latency', 'Latency'),
            ('throughput', 'Throughput'),
        ],
        help_text="Type of performance metric"
    )
    measured_at = models.DateTimeField(
        auto_now_add=True, 
        help_text="When the metric was measured"
    )
    context = models.JSONField(
        default=dict, 
        blank=True, 
        help_text="Additional context about the metric"
    )
    
    class Meta:
        db_table = 'ai_ops_model_performance'
        verbose_name = 'AI Model Performance'
        verbose_name_plural = 'AI Model Performance'
        ordering = ['-measured_at']
    
    def __str__(self):
        return f"{self.model.name} - {self.metric_name}: {self.metric_value}"