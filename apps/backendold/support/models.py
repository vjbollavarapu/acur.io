from django.db import models
from django.contrib.auth import get_user_model
from tenants.models import Tenant

User = get_user_model()


class SupportTicket(models.Model):
    """
    Customer support tickets
    """
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
        ('critical', 'Critical'),
    ]
    
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('in_progress', 'In Progress'),
        ('pending_customer', 'Pending Customer'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]
    
    CATEGORY_CHOICES = [
        ('technical', 'Technical Issue'),
        ('billing', 'Billing Question'),
        ('feature_request', 'Feature Request'),
        ('bug_report', 'Bug Report'),
        ('account', 'Account Issue'),
        ('integration', 'Integration Help'),
        ('training', 'Training Request'),
        ('other', 'Other'),
    ]
    
    # Ticket Details
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    
    # Assignment
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_tickets')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_tickets')
    
    # Context
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='support_tickets')
    
    # SLA Tracking
    sla_deadline = models.DateTimeField(null=True, blank=True)
    first_response_at = models.DateTimeField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    tags = models.JSONField(default=list, blank=True)
    attachments = models.JSONField(default=list, blank=True)
    
    class Meta:
        db_table = 'support_tickets'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'priority']),
            models.Index(fields=['tenant', 'created_at']),
            models.Index(fields=['assigned_to', 'status']),
        ]


class TicketComment(models.Model):
    """
    Comments on support tickets
    """
    ticket = models.ForeignKey(SupportTicket, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    
    # Metadata
    is_internal = models.BooleanField(default=False, help_text="Internal note not visible to customer")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'support_ticket_comments'
        ordering = ['created_at']


class KnowledgeBaseArticle(models.Model):
    """
    Knowledge base articles
    """
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    ]
    
    title = models.CharField(max_length=200)
    content = models.TextField()
    summary = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Categorization
    category = models.CharField(max_length=100)
    tags = models.JSONField(default=list, blank=True)
    
    # SEO and Search
    slug = models.SlugField(unique=True)
    meta_description = models.CharField(max_length=300, blank=True)
    search_keywords = models.JSONField(default=list, blank=True)
    
    # Analytics
    view_count = models.PositiveIntegerField(default=0)
    helpful_count = models.PositiveIntegerField(default=0)
    not_helpful_count = models.PositiveIntegerField(default=0)
    
    # Context
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='kb_articles')
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'support_knowledge_base_articles'
        ordering = ['-published_at', '-created_at']
        indexes = [
            models.Index(fields=['status', 'category']),
            models.Index(fields=['slug']),
        ]


class SupportFAQ(models.Model):
    """
    Frequently Asked Questions
    """
    question = models.CharField(max_length=300)
    answer = models.TextField()
    category = models.CharField(max_length=100)
    
    # Analytics
    view_count = models.PositiveIntegerField(default=0)
    helpful_count = models.PositiveIntegerField(default=0)
    
    # Context
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='faqs')
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    order = models.PositiveIntegerField(default=0)
    
    class Meta:
        db_table = 'support_faqs'
        ordering = ['order', 'question']


class SupportSLA(models.Model):
    """
    Service Level Agreement definitions
    """
    name = models.CharField(max_length=100)
    description = models.TextField()
    
    # SLA Metrics
    first_response_hours = models.PositiveIntegerField(help_text="Hours to first response")
    resolution_hours = models.PositiveIntegerField(help_text="Hours to resolution")
    
    # Priority Mapping
    priority = models.CharField(max_length=20, choices=SupportTicket.PRIORITY_CHOICES)
    
    # Context
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='slas')
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'support_slas'
        unique_together = ['tenant', 'priority']


class SupportSurvey(models.Model):
    """
    Customer satisfaction surveys
    """
    SURVEY_TYPES = [
        ('ticket_closure', 'Ticket Closure'),
        ('general_satisfaction', 'General Satisfaction'),
        ('feature_feedback', 'Feature Feedback'),
        ('support_quality', 'Support Quality'),
    ]
    
    survey_type = models.CharField(max_length=30, choices=SURVEY_TYPES)
    ticket = models.ForeignKey(SupportTicket, on_delete=models.CASCADE, null=True, blank=True, related_name='surveys')
    
    # Survey Responses
    satisfaction_rating = models.PositiveIntegerField(help_text="Rating from 1-5")
    response_text = models.TextField(blank=True)
    
    # Context
    respondent = models.ForeignKey(User, on_delete=models.CASCADE)
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='surveys')
    
    # Metadata
    submitted_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'support_surveys'
        ordering = ['-submitted_at']


class SupportTeam(models.Model):
    """
    Support team members and their specializations
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='support_profile')
    
    # Specializations
    specializations = models.JSONField(default=list, help_text="Areas of expertise")
    languages = models.JSONField(default=list, help_text="Languages spoken")
    
    # Availability
    is_available = models.BooleanField(default=True)
    max_tickets = models.PositiveIntegerField(default=10, help_text="Maximum concurrent tickets")
    current_tickets = models.PositiveIntegerField(default=0)
    
    # Performance Metrics
    tickets_resolved = models.PositiveIntegerField(default=0)
    average_resolution_time = models.FloatField(default=0, help_text="Average resolution time in hours")
    customer_satisfaction = models.FloatField(default=0, help_text="Average customer satisfaction rating")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'support_teams'


class SupportAutomation(models.Model):
    """
    Automated support responses and workflows
    """
    TRIGGER_TYPES = [
        ('keyword', 'Keyword Match'),
        ('category', 'Category Match'),
        ('priority', 'Priority Match'),
        ('time', 'Time Based'),
        ('escalation', 'Escalation'),
    ]
    
    name = models.CharField(max_length=100)
    description = models.TextField()
    trigger_type = models.CharField(max_length=20, choices=TRIGGER_TYPES)
    trigger_conditions = models.JSONField(default=dict)
    
    # Automation Actions
    auto_assign = models.BooleanField(default=False)
    auto_assign_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    auto_response = models.TextField(blank=True)
    auto_escalate = models.BooleanField(default=False)
    auto_escalate_after_hours = models.PositiveIntegerField(default=24)
    
    # Context
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='automations')
    
    # Metadata
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'support_automations'
