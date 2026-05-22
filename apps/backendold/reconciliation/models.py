from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
import uuid
import json

User = get_user_model()


class TransactionImport(models.Model):
    """
    Transaction import records
    """
    STATUS_CHOICES = [
        ('uploaded', 'Uploaded'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    SOURCE_SYSTEM_CHOICES = [
        ('bank', 'Bank'),
        ('erp', 'ERP System'),
        ('manual', 'Manual Upload'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='transaction_imports')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transaction_imports')
    
    # File information
    file_name = models.CharField(max_length=255)
    file_path = models.CharField(max_length=500)
    file_type = models.CharField(max_length=20, choices=[
        ('csv', 'CSV'),
        ('excel', 'Excel'),
        ('json', 'JSON'),
    ])
    source_system = models.CharField(max_length=20, choices=SOURCE_SYSTEM_CHOICES)
    
    # Processing information
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='uploaded')
    mapping_config = models.JSONField(default=dict, help_text="Field mapping configuration")
    
    # Results
    total_records = models.PositiveIntegerField(default=0)
    valid_records = models.PositiveIntegerField(default=0)
    invalid_records = models.PositiveIntegerField(default=0)
    error_details = models.JSONField(default=list, help_text="Detailed error information")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'transaction_imports'
        verbose_name = 'Transaction Import'
        verbose_name_plural = 'Transaction Imports'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.file_name} ({self.status})"


class Transaction(models.Model):
    """
    Individual transaction records
    """
    TRANSACTION_TYPE_CHOICES = [
        ('debit', 'Debit'),
        ('credit', 'Credit'),
        ('transfer', 'Transfer'),
        ('fee', 'Fee'),
        ('interest', 'Interest'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('matched', 'Matched'),
        ('unmatched', 'Unmatched'),
        ('flagged', 'Flagged'),
        ('reconciled', 'Reconciled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='transactions')
    import_record = models.ForeignKey(TransactionImport, on_delete=models.CASCADE, related_name='transactions', null=True, blank=True)
    
    # Transaction details
    transaction_id = models.CharField(max_length=100, help_text="Original transaction ID from source")
    transaction_date = models.DateField()
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    currency = models.CharField(max_length=3, default='USD')
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPE_CHOICES)
    
    # Description and reference
    description = models.TextField(blank=True)
    reference = models.CharField(max_length=255, blank=True)
    category = models.CharField(max_length=100, blank=True)
    
    # Account information
    account_number = models.CharField(max_length=100, blank=True)
    account_name = models.CharField(max_length=255, blank=True)
    
    # Status and matching
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    matched_transaction = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='matching_transactions')
    match_confidence = models.FloatField(null=True, blank=True, help_text="AI confidence score for match")
    
    # Source information
    source_system = models.CharField(max_length=50)
    source_data = models.JSONField(default=dict, help_text="Original data from source system")
    
    # Flags and notes
    is_flagged = models.BooleanField(default=False)
    flag_reason = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'transactions'
        verbose_name = 'Transaction'
        verbose_name_plural = 'Transactions'
        ordering = ['-transaction_date', '-created_at']
        unique_together = ['tenant', 'transaction_id', 'source_system']
    
    def __str__(self):
        return f"{self.transaction_id} - {self.amount} {self.currency}"


class ReconciliationJob(models.Model):
    """
    AI-powered reconciliation jobs
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='normal')
    
    # Configuration
    config = models.JSONField(default=dict, help_text="Reconciliation configuration")
    ai_model = models.CharField(max_length=100, default='default', help_text="AI model to use")
    confidence_threshold = models.FloatField(default=0.8, help_text="Minimum confidence for matches")
    
    # Data sources
    source_data = models.JSONField(default=dict, help_text="Source data configuration")
    target_data = models.JSONField(default=dict, help_text="Target data configuration")
    
    # Results
    total_records = models.PositiveIntegerField(default=0)
    matched_records = models.PositiveIntegerField(default=0)
    unmatched_records = models.PositiveIntegerField(default=0)
    confidence_scores = models.JSONField(default=list)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_reconciliation_jobs')
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='reconciliation_jobs')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'reconciliation_jobs'
        verbose_name = 'Reconciliation Job'
        verbose_name_plural = 'Reconciliation Jobs'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.status})"


class ReconciliationResult(models.Model):
    """
    Individual reconciliation results
    """
    MATCH_TYPE_CHOICES = [
        ('exact', 'Exact Match'),
        ('fuzzy', 'Fuzzy Match'),
        ('ai_suggested', 'AI Suggested'),
        ('manual', 'Manual Match'),
        ('unmatched', 'Unmatched'),
    ]
    
    job = models.ForeignKey(ReconciliationJob, on_delete=models.CASCADE, related_name='results')
    source_record_id = models.CharField(max_length=100)
    target_record_id = models.CharField(max_length=100, blank=True, null=True)
    match_type = models.CharField(max_length=20, choices=MATCH_TYPE_CHOICES)
    confidence_score = models.FloatField(null=True, blank=True)
    
    # Record data
    source_data = models.JSONField()
    target_data = models.JSONField(default=dict)
    
    # AI analysis
    ai_analysis = models.JSONField(default=dict, help_text="AI analysis results")
    suggested_matches = models.JSONField(default=list, help_text="AI suggested matches")
    
    # Manual review
    is_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'reconciliation_results'
        verbose_name = 'Reconciliation Result'
        verbose_name_plural = 'Reconciliation Results'
        unique_together = ['job', 'source_record_id']
    
    def __str__(self):
        return f"{self.job.name} - {self.source_record_id}"


class ReconciliationRule(models.Model):
    """
    Rules for automated reconciliation
    """
    RULE_TYPE_CHOICES = [
        ('exact_match', 'Exact Match'),
        ('fuzzy_match', 'Fuzzy Match'),
        ('range_match', 'Range Match'),
        ('custom', 'Custom Logic'),
    ]
    
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    rule_type = models.CharField(max_length=20, choices=RULE_TYPE_CHOICES)
    is_active = models.BooleanField(default=True)
    
    # Rule configuration
    source_field = models.CharField(max_length=100)
    target_field = models.CharField(max_length=100)
    match_criteria = models.JSONField(default=dict)
    weight = models.FloatField(default=1.0, help_text="Weight for scoring")
    
    # Conditions
    conditions = models.JSONField(default=dict, help_text="Additional conditions")
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='reconciliation_rules')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'reconciliation_rules'
        verbose_name = 'Reconciliation Rule'
        verbose_name_plural = 'Reconciliation Rules'
    
    def __str__(self):
        return f"{self.name} ({self.rule_type})"


class AIModel(models.Model):
    """
    AI models for reconciliation
    """
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('training', 'Training'),
        ('inactive', 'Inactive'),
        ('deprecated', 'Deprecated'),
    ]
    
    name = models.CharField(max_length=100, unique=True)
    version = models.CharField(max_length=20)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    
    # Model configuration
    model_type = models.CharField(max_length=50, default='transformer')
    parameters = models.JSONField(default=dict)
    training_data = models.JSONField(default=dict)
    
    # Performance metrics
    accuracy = models.FloatField(null=True, blank=True)
    precision = models.FloatField(null=True, blank=True)
    recall = models.FloatField(null=True, blank=True)
    f1_score = models.FloatField(null=True, blank=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_trained_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'ai_models'
        verbose_name = 'AI Model'
        verbose_name_plural = 'AI Models'
        unique_together = ['name', 'version']
    
    def __str__(self):
        return f"{self.name} v{self.version}"


class AIMatch(models.Model):
    """
    AI-generated match suggestions between transactions
    """
    MATCH_TYPE_CHOICES = [
        ('exact', 'Exact Match'),
        ('tolerance', 'Tolerance Match'),
        ('fuzzy', 'Fuzzy Match'),
        ('ml_suggested', 'ML Suggested'),
        ('rejected', 'Rejected'),
    ]
    
    STATUS_CHOICES = [
        ('suggested', 'Suggested'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('pending_review', 'Pending Review'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='ai_matches')
    
    # Source and target transactions
    source_transaction = models.ForeignKey(Transaction, on_delete=models.CASCADE, related_name='ai_match_sources')
    target_transaction = models.ForeignKey(Transaction, on_delete=models.CASCADE, related_name='ai_match_targets')
    
    # Match details
    match_type = models.CharField(max_length=20, choices=MATCH_TYPE_CHOICES)
    confidence_score = models.FloatField(help_text="AI confidence score (0-1)")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='suggested')
    
    # AI analysis
    ai_model = models.ForeignKey(AIModel, on_delete=models.SET_NULL, null=True, blank=True)
    matching_factors = models.JSONField(default=dict, help_text="Factors that contributed to the match")
    similarity_scores = models.JSONField(default=dict, help_text="Similarity scores for different fields")
    
    # Tolerance matching details
    amount_tolerance = models.FloatField(null=True, blank=True, help_text="Amount difference tolerance used")
    date_tolerance = models.IntegerField(null=True, blank=True, help_text="Date difference tolerance in days")
    
    # Manual review
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_notes = models.TextField(blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'ai_matches'
        verbose_name = 'AI Match'
        verbose_name_plural = 'AI Matches'
        unique_together = ['source_transaction', 'target_transaction']
        ordering = ['-confidence_score', '-created_at']
    
    def __str__(self):
        return f"AI Match: {self.source_transaction.transaction_id} -> {self.target_transaction.transaction_id} ({self.confidence_score:.2f})"


class AIExplanation(models.Model):
    """
    AI-generated explanations for unmatched transactions
    """
    EXPLANATION_TYPE_CHOICES = [
        ('no_match', 'No Match Found'),
        ('low_confidence', 'Low Confidence Match'),
        ('multiple_matches', 'Multiple Potential Matches'),
        ('anomaly', 'Anomaly Detected'),
        ('rule_violation', 'Rule Violation'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='ai_explanations')
    
    # Transaction being explained
    transaction = models.ForeignKey(Transaction, on_delete=models.CASCADE, related_name='ai_explanations')
    
    # Explanation details
    explanation_type = models.CharField(max_length=20, choices=EXPLANATION_TYPE_CHOICES)
    title = models.CharField(max_length=200)
    description = models.TextField()
    severity = models.CharField(max_length=20, choices=[
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ], default='medium')
    
    # AI analysis
    ai_model = models.ForeignKey(AIModel, on_delete=models.SET_NULL, null=True, blank=True)
    analysis_data = models.JSONField(default=dict, help_text="Detailed AI analysis data")
    suggested_actions = models.JSONField(default=list, help_text="Suggested actions to resolve")
    
    # Related matches
    related_matches = models.ManyToManyField(AIMatch, blank=True, help_text="Related match suggestions")
    
    # Resolution
    is_resolved = models.BooleanField(default=False)
    resolved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    resolution_notes = models.TextField(blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'ai_explanations'
        verbose_name = 'AI Explanation'
        verbose_name_plural = 'AI Explanations'
        ordering = ['-severity', '-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.transaction.transaction_id}"


class ReconciliationReport(models.Model):
    """
    Reconciliation reports with version history
    """
    REPORT_TYPE_CHOICES = [
        ('standard', 'Standard Report'),
        ('detailed', 'Detailed Report'),
        ('summary', 'Summary Report'),
        ('anomaly', 'Anomaly Report'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='reconciliation_reports')
    
    # Report details
    name = models.CharField(max_length=200)
    report_type = models.CharField(max_length=20, choices=REPORT_TYPE_CHOICES, default='standard')
    version = models.PositiveIntegerField(default=1)
    
    # Associated job
    reconciliation_job = models.ForeignKey(ReconciliationJob, on_delete=models.CASCADE, related_name='reports')
    
    # Report content
    summary = models.JSONField(default=dict, help_text="Report summary statistics")
    matched_transactions = models.JSONField(default=list, help_text="List of matched transactions")
    unmatched_transactions = models.JSONField(default=list, help_text="List of unmatched transactions")
    anomalies = models.JSONField(default=list, help_text="List of detected anomalies")
    
    # File generation
    report_file_path = models.CharField(max_length=500, blank=True)
    report_file_size = models.PositiveIntegerField(null=True, blank=True)
    report_format = models.CharField(max_length=10, choices=[
        ('pdf', 'PDF'),
        ('excel', 'Excel'),
        ('csv', 'CSV'),
        ('json', 'JSON'),
    ], default='pdf')
    
    # Metadata
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    generated_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'reconciliation_reports'
        verbose_name = 'Reconciliation Report'
        verbose_name_plural = 'Reconciliation Reports'
        unique_together = ['tenant', 'name', 'version']
        ordering = ['-generated_at']
    
    def __str__(self):
        return f"{self.name} v{self.version} ({self.report_type})"


class ReconciliationVersion(models.Model):
    """
    Version history for reconciliation results
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='reconciliation_versions')
    
    # Version details
    version_number = models.PositiveIntegerField()
    description = models.TextField(blank=True)
    change_summary = models.JSONField(default=dict, help_text="Summary of changes made")
    
    # Associated entities
    reconciliation_job = models.ForeignKey(ReconciliationJob, on_delete=models.CASCADE, related_name='versions')
    reconciliation_report = models.ForeignKey(ReconciliationReport, on_delete=models.CASCADE, related_name='versions', null=True, blank=True)
    
    # Version data
    snapshot_data = models.JSONField(default=dict, help_text="Complete snapshot of reconciliation state")
    
    # Change tracking
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'reconciliation_versions'
        verbose_name = 'Reconciliation Version'
        verbose_name_plural = 'Reconciliation Versions'
        unique_together = ['reconciliation_job', 'version_number']
        ordering = ['-version_number']
    
    def __str__(self):
        return f"{self.reconciliation_job.name} - Version {self.version_number}"


class MatchRule(models.Model):
    """
    Configurable matching rules for different scenarios
    """
    RULE_TYPE_CHOICES = [
        ('exact_amount_date', 'Exact Amount + Date'),
        ('tolerance_amount', 'Amount Tolerance'),
        ('fuzzy_description', 'Fuzzy Description Match'),
        ('account_match', 'Account Match'),
        ('reference_match', 'Reference Match'),
        ('ml_prediction', 'ML Prediction'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='match_rules')
    
    # Rule details
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    rule_type = models.CharField(max_length=30, choices=RULE_TYPE_CHOICES)
    is_active = models.BooleanField(default=True)
    priority = models.PositiveIntegerField(default=100, help_text="Lower number = higher priority")
    
    # Configuration
    config = models.JSONField(default=dict, help_text="Rule-specific configuration")
    weight = models.FloatField(default=1.0, help_text="Weight in overall scoring")
    
    # Conditions
    conditions = models.JSONField(default=dict, help_text="Conditions when this rule applies")
    
    # Performance tracking
    usage_count = models.PositiveIntegerField(default=0)
    success_rate = models.FloatField(default=0.0)
    last_used = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'match_rules'
        verbose_name = 'Match Rule'
        verbose_name_plural = 'Match Rules'
        ordering = ['priority', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.rule_type})"