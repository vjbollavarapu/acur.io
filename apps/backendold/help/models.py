from django.db import models
from django.contrib.auth import get_user_model
from tenants.models import Tenant

User = get_user_model()


class HelpArticle(models.Model):
    """
    Help articles and documentation
    """
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    ]
    
    CATEGORY_CHOICES = [
        ('getting_started', 'Getting Started'),
        ('reconciliation', 'Reconciliation'),
        ('compliance', 'Compliance'),
        ('integrations', 'Integrations'),
        ('billing', 'Billing'),
        ('troubleshooting', 'Troubleshooting'),
        ('api', 'API Documentation'),
        ('admin', 'Administration'),
    ]
    
    # Article Details
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    content = models.TextField()
    summary = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    
    # SEO and Search
    meta_description = models.CharField(max_length=300, blank=True)
    keywords = models.JSONField(default=list, blank=True)
    
    # Analytics
    view_count = models.PositiveIntegerField(default=0)
    helpful_count = models.PositiveIntegerField(default=0)
    not_helpful_count = models.PositiveIntegerField(default=0)
    
    # Context
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='help_articles')
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'help_articles'
        ordering = ['-published_at', '-created_at']
        indexes = [
            models.Index(fields=['status', 'category']),
            models.Index(fields=['slug']),
        ]


class HelpTooltip(models.Model):
    """
    In-app tooltips and contextual help
    """
    TRIGGER_TYPES = [
        ('hover', 'Hover'),
        ('click', 'Click'),
        ('focus', 'Focus'),
        ('auto', 'Auto Show'),
    ]
    
    # Tooltip Details
    element_id = models.CharField(max_length=100, help_text="CSS ID or selector")
    title = models.CharField(max_length=200)
    content = models.TextField()
    trigger_type = models.CharField(max_length=20, choices=TRIGGER_TYPES, default='hover')
    
    # Positioning
    position = models.CharField(max_length=20, default='top', help_text="top, bottom, left, right")
    placement = models.CharField(max_length=20, default='auto', help_text="auto, start, end")
    
    # Behavior
    show_delay = models.IntegerField(default=0, help_text="Delay in milliseconds")
    hide_delay = models.IntegerField(default=0, help_text="Delay in milliseconds")
    max_width = models.IntegerField(default=300, help_text="Maximum width in pixels")
    
    # Context
    page_url = models.CharField(max_length=200, blank=True, help_text="Specific page URL (optional)")
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='tooltips')
    
    # Metadata
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'help_tooltips'
        ordering = ['element_id']


class DemoData(models.Model):
    """
    Demo data for demonstration mode
    """
    DATA_TYPES = [
        ('transactions', 'Bank Transactions'),
        ('reconciliations', 'Reconciliation Data'),
        ('compliance', 'Compliance Data'),
        ('users', 'User Data'),
        ('tenants', 'Tenant Data'),
    ]
    
    # Demo Data Details
    name = models.CharField(max_length=100)
    description = models.TextField()
    data_type = models.CharField(max_length=20, choices=DATA_TYPES)
    data_json = models.JSONField(help_text="Demo data in JSON format")
    
    # Context
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='demo_data')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    
    # Metadata
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'help_demo_data'
        ordering = ['name']


class Language(models.Model):
    """
    Supported languages for internationalization
    """
    # Language Details
    code = models.CharField(max_length=5, unique=True, help_text="Language code (e.g., 'en', 'es', 'fr')")
    name = models.CharField(max_length=100, help_text="Language name (e.g., 'English', 'Spanish')")
    native_name = models.CharField(max_length=100, help_text="Native language name")
    
    # Localization
    date_format = models.CharField(max_length=20, default='%Y-%m-%d')
    time_format = models.CharField(max_length=20, default='%H:%M:%S')
    currency_code = models.CharField(max_length=3, default='USD')
    currency_symbol = models.CharField(max_length=5, default='$')
    
    # Metadata
    is_active = models.BooleanField(default=True)
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'help_languages'
        ordering = ['name']


class Translation(models.Model):
    """
    Translations for internationalization
    """
    # Translation Details
    key = models.CharField(max_length=200, help_text="Translation key")
    text = models.TextField(help_text="Translated text")
    context = models.CharField(max_length=100, blank=True, help_text="Context for the translation")
    
    # Language
    language = models.ForeignKey(Language, on_delete=models.CASCADE, related_name='translations')
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'help_translations'
        unique_together = ['key', 'language']
        ordering = ['key']


class UserPreference(models.Model):
    """
    User preferences for help and interface
    """
    # User Preferences
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='help_preferences')
    language = models.ForeignKey(Language, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Help Preferences
    show_tooltips = models.BooleanField(default=True)
    show_demo_mode = models.BooleanField(default=True)
    help_level = models.CharField(max_length=20, choices=[
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ], default='beginner')
    
    # Interface Preferences
    theme = models.CharField(max_length=20, choices=[
        ('light', 'Light'),
        ('dark', 'Dark'),
        ('auto', 'Auto'),
    ], default='auto')
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'help_user_preferences'