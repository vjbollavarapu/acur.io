from django.db import models
from django.contrib.auth import get_user_model
from tenants.models import Tenant

User = get_user_model()


class PilotProgram(models.Model):
    """
    Pilot program management
    """
    STATUS_CHOICES = [
        ('planning', 'Planning'),
        ('recruiting', 'Recruiting'),
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    # Program Details
    name = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='planning')
    
    # Timeline
    start_date = models.DateField()
    end_date = models.DateField()
    target_participants = models.PositiveIntegerField(default=3)
    
    # Success Criteria
    success_metrics = models.JSONField(default=list, help_text="List of success metrics")
    success_threshold = models.FloatField(default=0.8, help_text="Success threshold (0-1)")
    
    # Context
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'pilot_programs'
        ordering = ['-created_at']


class PilotParticipant(models.Model):
    """
    Pilot program participants
    """
    STATUS_CHOICES = [
        ('invited', 'Invited'),
        ('accepted', 'Accepted'),
        ('onboarded', 'Onboarded'),
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('withdrawn', 'Withdrawn'),
    ]
    
    # Participant Details
    program = models.ForeignKey(PilotProgram, on_delete=models.CASCADE, related_name='participants')
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='pilot_participations')
    primary_contact = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pilot_participations')
    
    # Status and Timeline
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='invited')
    invited_at = models.DateTimeField(auto_now_add=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    onboarded_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Feedback
    feedback_score = models.FloatField(null=True, blank=True, help_text="Overall satisfaction score (1-5)")
    feedback_comments = models.TextField(blank=True)
    would_recommend = models.BooleanField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'pilot_participants'
        unique_together = ['program', 'tenant']


class PilotFeedback(models.Model):
    """
    Feedback from pilot participants
    """
    FEEDBACK_TYPES = [
        ('weekly', 'Weekly Check-in'),
        ('milestone', 'Milestone Review'),
        ('final', 'Final Review'),
        ('ad_hoc', 'Ad-hoc Feedback'),
    ]
    
    # Feedback Details
    participant = models.ForeignKey(PilotParticipant, on_delete=models.CASCADE, related_name='feedback')
    feedback_type = models.CharField(max_length=20, choices=FEEDBACK_TYPES)
    content = models.TextField()
    
    # Ratings
    ease_of_use = models.IntegerField(choices=[(i, i) for i in range(1, 6)], help_text="1-5 rating")
    feature_completeness = models.IntegerField(choices=[(i, i) for i in range(1, 6)], help_text="1-5 rating")
    performance = models.IntegerField(choices=[(i, i) for i in range(1, 6)], help_text="1-5 rating")
    support_quality = models.IntegerField(choices=[(i, i) for i in range(1, 6)], help_text="1-5 rating")
    
    # Suggestions
    suggestions = models.TextField(blank=True)
    pain_points = models.TextField(blank=True)
    feature_requests = models.TextField(blank=True)
    
    # Metadata
    submitted_at = models.DateTimeField(auto_now_add=True)
    submitted_by = models.ForeignKey(User, on_delete=models.CASCADE)
    
    class Meta:
        db_table = 'pilot_feedback'
        ordering = ['-submitted_at']


class CaseStudy(models.Model):
    """
    Case studies from pilot program
    """
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('review', 'Under Review'),
        ('approved', 'Approved'),
        ('published', 'Published'),
    ]
    
    # Case Study Details
    title = models.CharField(max_length=200)
    subtitle = models.CharField(max_length=300, blank=True)
    content = models.TextField()
    executive_summary = models.TextField()
    
    # Participant Information
    participant = models.ForeignKey(PilotParticipant, on_delete=models.CASCADE, related_name='case_studies')
    industry = models.CharField(max_length=100)
    company_size = models.CharField(max_length=50)
    use_case = models.CharField(max_length=200)
    
    # Results
    time_saved = models.CharField(max_length=100, blank=True, help_text="e.g., '50% reduction in processing time'")
    cost_savings = models.CharField(max_length=100, blank=True, help_text="e.g., '$10,000 annually'")
    efficiency_gains = models.CharField(max_length=100, blank=True, help_text="e.g., '3x faster reconciliation'")
    
    # Metrics
    before_metrics = models.JSONField(default=dict, help_text="Metrics before using Acurio")
    after_metrics = models.JSONField(default=dict, help_text="Metrics after using Acurio")
    
    # Media
    testimonial_quote = models.TextField(blank=True)
    testimonial_author = models.CharField(max_length=200, blank=True)
    testimonial_title = models.CharField(max_length=200, blank=True)
    testimonial_company = models.CharField(max_length=200, blank=True)
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_case_studies')
    approved_at = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'pilot_case_studies'
        ordering = ['-created_at']


class PilotMetrics(models.Model):
    """
    Metrics and KPIs for pilot program
    """
    # Metrics Details
    participant = models.ForeignKey(PilotParticipant, on_delete=models.CASCADE, related_name='metrics')
    metric_name = models.CharField(max_length=100)
    metric_value = models.FloatField()
    metric_unit = models.CharField(max_length=50, blank=True)
    
    # Context
    measurement_date = models.DateField()
    baseline_value = models.FloatField(null=True, blank=True, help_text="Baseline value for comparison")
    target_value = models.FloatField(null=True, blank=True, help_text="Target value")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'pilot_metrics'
        ordering = ['-measurement_date']


class PilotOnboarding(models.Model):
    """
    Pilot participant onboarding process
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('skipped', 'Skipped'),
    ]
    
    # Onboarding Details
    participant = models.ForeignKey(PilotParticipant, on_delete=models.CASCADE, related_name='onboarding_steps')
    step_name = models.CharField(max_length=100)
    step_description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Timeline
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    due_date = models.DateTimeField(null=True, blank=True)
    
    # Resources
    documentation_url = models.URLField(blank=True)
    video_url = models.URLField(blank=True)
    checklist_items = models.JSONField(default=list, help_text="List of checklist items")
    
    # Metadata
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'pilot_onboarding'
        ordering = ['order']


class PilotSuccessStory(models.Model):
    """
    Success stories from pilot program
    """
    # Story Details
    participant = models.ForeignKey(PilotParticipant, on_delete=models.CASCADE, related_name='success_stories')
    title = models.CharField(max_length=200)
    story = models.TextField()
    
    # Impact
    business_impact = models.TextField()
    technical_impact = models.TextField()
    user_feedback = models.TextField()
    
    # Media
    screenshot_url = models.URLField(blank=True)
    video_url = models.URLField(blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    is_featured = models.BooleanField(default=False)
    
    class Meta:
        db_table = 'pilot_success_stories'
        ordering = ['-created_at']
