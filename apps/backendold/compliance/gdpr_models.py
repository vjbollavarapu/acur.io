from django.db import models
from django.contrib.auth import get_user_model
from tenants.models import Tenant

User = get_user_model()


class DataSubject(models.Model):
    """
    GDPR Data Subject - represents individuals whose data is processed
    """
    CONSENT_STATUS_CHOICES = [
        ('given', 'Consent Given'),
        ('withdrawn', 'Consent Withdrawn'),
        ('not_required', 'Not Required'),
        ('expired', 'Expired'),
    ]
    
    # Personal Information
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    
    # Consent Management
    consent_status = models.CharField(max_length=20, choices=CONSENT_STATUS_CHOICES, default='not_required')
    consent_given_at = models.DateTimeField(null=True, blank=True)
    consent_withdrawn_at = models.DateTimeField(null=True, blank=True)
    consent_purpose = models.TextField(help_text="Purpose for which consent was given")
    
    # Data Processing
    data_categories = models.JSONField(default=list, help_text="Categories of personal data processed")
    processing_purposes = models.JSONField(default=list, help_text="Purposes of processing")
    retention_period = models.IntegerField(help_text="Retention period in days", default=2555)  # 7 years default
    
    # Context
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='data_subjects')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'compliance_data_subjects'
        unique_together = ['email', 'tenant']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['tenant', 'consent_status']),
        ]


class DataProcessingActivity(models.Model):
    """
    GDPR Data Processing Activity - records of processing activities
    """
    LEGAL_BASIS_CHOICES = [
        ('consent', 'Consent'),
        ('contract', 'Contract'),
        ('legal_obligation', 'Legal Obligation'),
        ('vital_interests', 'Vital Interests'),
        ('public_task', 'Public Task'),
        ('legitimate_interests', 'Legitimate Interests'),
    ]
    
    name = models.CharField(max_length=200)
    description = models.TextField()
    purpose = models.TextField()
    legal_basis = models.CharField(max_length=20, choices=LEGAL_BASIS_CHOICES)
    
    # Data Categories
    data_categories = models.JSONField(default=list)
    special_categories = models.JSONField(default=list, help_text="Special categories of personal data")
    
    # Recipients and Transfers
    recipients = models.JSONField(default=list, help_text="Categories of recipients")
    third_country_transfers = models.BooleanField(default=False)
    safeguards = models.TextField(blank=True, help_text="Safeguards for third country transfers")
    
    # Retention and Security
    retention_period = models.IntegerField(help_text="Retention period in days")
    security_measures = models.JSONField(default=list, help_text="Technical and organizational measures")
    
    # Context
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='processing_activities')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'compliance_processing_activities'
        ordering = ['-created_at']


class DataBreach(models.Model):
    """
    GDPR Data Breach - records of personal data breaches
    """
    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    STATUS_CHOICES = [
        ('detected', 'Detected'),
        ('investigating', 'Investigating'),
        ('contained', 'Contained'),
        ('resolved', 'Resolved'),
        ('reported', 'Reported to Authority'),
    ]
    
    # Breach Details
    description = models.TextField()
    breach_type = models.CharField(max_length=100, help_text="Type of breach (e.g., unauthorized access, data loss)")
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='detected')
    
    # Impact Assessment
    data_categories_affected = models.JSONField(default=list)
    number_of_affected_subjects = models.IntegerField(null=True, blank=True)
    potential_risks = models.TextField()
    measures_taken = models.TextField()
    
    # Timeline
    detected_at = models.DateTimeField()
    contained_at = models.DateTimeField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    reported_to_authority_at = models.DateTimeField(null=True, blank=True)
    notified_subjects_at = models.DateTimeField(null=True, blank=True)
    
    # Context
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='data_breaches')
    reported_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'compliance_data_breaches'
        ordering = ['-detected_at']


class DataSubjectRequest(models.Model):
    """
    GDPR Data Subject Rights - requests from data subjects
    """
    REQUEST_TYPES = [
        ('access', 'Right of Access'),
        ('rectification', 'Right of Rectification'),
        ('erasure', 'Right of Erasure'),
        ('portability', 'Data Portability'),
        ('objection', 'Right to Object'),
        ('restriction', 'Right to Restriction'),
    ]
    
    STATUS_CHOICES = [
        ('received', 'Received'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('rejected', 'Rejected'),
    ]
    
    # Request Details
    request_type = models.CharField(max_length=20, choices=REQUEST_TYPES)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='received')
    
    # Data Subject
    data_subject = models.ForeignKey(DataSubject, on_delete=models.CASCADE, related_name='requests')
    requester_email = models.EmailField()
    requester_name = models.CharField(max_length=200)
    
    # Processing
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    response = models.TextField(blank=True)
    documents = models.JSONField(default=list, help_text="Attached documents")
    
    # Timeline
    received_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Legal Basis
    legal_basis = models.CharField(max_length=100, blank=True)
    verification_method = models.CharField(max_length=100, blank=True)
    
    class Meta:
        db_table = 'compliance_data_subject_requests'
        ordering = ['-received_at']


class ConsentRecord(models.Model):
    """
    GDPR Consent Records - detailed consent tracking
    """
    CONSENT_TYPES = [
        ('explicit', 'Explicit Consent'),
        ('implied', 'Implied Consent'),
        ('opt_in', 'Opt-in'),
        ('opt_out', 'Opt-out'),
    ]
    
    # Consent Details
    consent_type = models.CharField(max_length=20, choices=CONSENT_TYPES)
    purpose = models.TextField()
    specific_consent = models.BooleanField(default=False, help_text="Specific and informed consent")
    freely_given = models.BooleanField(default=False, help_text="Freely given consent")
    unambiguous = models.BooleanField(default=False, help_text="Unambiguous consent")
    
    # Data Subject
    data_subject = models.ForeignKey(DataSubject, on_delete=models.CASCADE, related_name='consent_records')
    
    # Consent Mechanism
    consent_method = models.CharField(max_length=100, help_text="How consent was obtained")
    consent_statement = models.TextField(help_text="Exact consent statement")
    withdrawal_method = models.CharField(max_length=100, help_text="How to withdraw consent")
    
    # Timeline
    given_at = models.DateTimeField()
    withdrawn_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'compliance_consent_records'
        ordering = ['-given_at']


class DataRetentionPolicy(models.Model):
    """
    GDPR Data Retention Policies
    """
    RETENTION_TYPES = [
        ('fixed', 'Fixed Period'),
        ('business_need', 'Business Need'),
        ('legal_requirement', 'Legal Requirement'),
        ('consent_based', 'Consent Based'),
    ]
    
    name = models.CharField(max_length=200)
    description = models.TextField()
    retention_type = models.CharField(max_length=20, choices=RETENTION_TYPES)
    retention_period_days = models.IntegerField()
    
    # Data Categories
    data_categories = models.JSONField(default=list)
    processing_purposes = models.JSONField(default=list)
    
    # Legal Basis
    legal_basis = models.CharField(max_length=100)
    regulatory_requirements = models.TextField(blank=True)
    
    # Implementation
    automated_deletion = models.BooleanField(default=False)
    review_frequency = models.IntegerField(help_text="Review frequency in days", default=365)
    
    # Context
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='retention_policies')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'compliance_retention_policies'
        ordering = ['name']


class PrivacyImpactAssessment(models.Model):
    """
    GDPR Privacy Impact Assessment (PIA)
    """
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('review', 'Under Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    # Assessment Details
    title = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Processing Activity
    processing_activity = models.ForeignKey(DataProcessingActivity, on_delete=models.CASCADE, related_name='pias')
    
    # Risk Assessment
    high_risk_processing = models.BooleanField(default=False)
    risk_factors = models.JSONField(default=list)
    risk_level = models.CharField(max_length=20, choices=[
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ])
    
    # Mitigation Measures
    mitigation_measures = models.TextField()
    residual_risks = models.TextField()
    
    # Approval
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    
    # Context
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='pias')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_pias')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'compliance_privacy_impact_assessments'
        ordering = ['-created_at']
