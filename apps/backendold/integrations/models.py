from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from tenants.models import Tenant
import uuid
import json

User = get_user_model()

class Connector(models.Model):
    """Integration connector for external systems"""
    
    CONNECTOR_TYPES = [
        ('ERP', 'ERP System'),
        ('Bank', 'Banking System'),
        ('Payment', 'Payment Gateway'),
        ('Accounting', 'Accounting Software'),
        ('CRM', 'Customer Relationship Management'),
        ('HR', 'Human Resources'),
        ('Inventory', 'Inventory Management'),
        ('QuickBooks', 'QuickBooks'),
        ('Xero', 'Xero'),
        ('MYOB', 'MYOB'),
        ('SAP', 'SAP'),
        ('Oracle_NetSuite', 'Oracle NetSuite'),
        ('CSV', 'CSV Import'),
        ('Excel', 'Excel Import'),
        ('PDF', 'PDF Import'),
    ]
    
    STATUS_CHOICES = [
        ('connected', 'Connected'),
        ('disconnected', 'Disconnected'),
        ('error', 'Error'),
        ('syncing', 'Syncing'),
        ('maintenance', 'Maintenance'),
    ]
    
    SYNC_FREQUENCY_CHOICES = [
        ('real-time', 'Real-time'),
        ('hourly', 'Hourly'),
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='connectors')
    name = models.CharField(max_length=255)
    type = models.CharField(max_length=50, choices=CONNECTOR_TYPES)
    provider = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='disconnected')
    
    # Connection details
    api_endpoint = models.URLField(blank=True, null=True)
    api_version = models.CharField(max_length=20, blank=True, null=True)
    sync_frequency = models.CharField(max_length=20, choices=SYNC_FREQUENCY_CHOICES, default='daily')
    
    # Health and performance metrics
    health_score = models.IntegerField(default=0, help_text="Health score from 0-100")
    total_records = models.BigIntegerField(default=0)
    last_sync = models.DateTimeField(blank=True, null=True)
    next_sync = models.DateTimeField(blank=True, null=True)
    last_error = models.TextField(blank=True, null=True)
    
    # Configuration
    configuration = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_connectors')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        unique_together = ['tenant', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.provider})"
    
    @property
    def is_healthy(self):
        return self.health_score >= 80
    
    @property
    def sync_status(self):
        if self.status == 'connected':
            return 'healthy'
        elif self.status == 'error':
            return 'error'
        elif self.status == 'syncing':
            return 'syncing'
        else:
            return 'disconnected'


class ApiKey(models.Model):
    """API keys for external system integrations"""
    
    PERMISSION_CHOICES = [
        ('read', 'Read Only'),
        ('write', 'Write'),
        ('sync', 'Synchronization'),
        ('admin', 'Administration'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    connector = models.ForeignKey(Connector, on_delete=models.CASCADE, related_name='api_keys')
    name = models.CharField(max_length=255)
    key = models.CharField(max_length=500)  # Encrypted in practice
    masked_key = models.CharField(max_length=100)
    permissions = models.JSONField(default=list)
    
    # Usage tracking
    last_used = models.DateTimeField(blank=True, null=True)
    usage_count = models.BigIntegerField(default=0)
    
    # Security
    is_active = models.BooleanField(default=True)
    expires_at = models.DateTimeField(blank=True, null=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_api_keys')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.connector.name})"
    
    @property
    def is_expired(self):
        if not self.expires_at:
            return False
        return self.expires_at < timezone.now()
    
    def mask_key(self):
        """Create a masked version of the API key for display"""
        if len(self.key) <= 8:
            return '*' * len(self.key)
        return self.key[:4] + '*' * (len(self.key) - 8) + self.key[-4:]


class SyncLog(models.Model):
    """Log of synchronization activities"""
    
    STATUS_CHOICES = [
        ('success', 'Success'),
        ('error', 'Error'),
        ('partial', 'Partial Success'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    connector = models.ForeignKey(Connector, on_delete=models.CASCADE, related_name='sync_logs')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    
    # Sync metrics
    records_processed = models.BigIntegerField(default=0)
    records_synced = models.BigIntegerField(default=0)
    records_failed = models.BigIntegerField(default=0)
    records_skipped = models.BigIntegerField(default=0)
    
    # Timing
    started_at = models.DateTimeField()
    completed_at = models.DateTimeField(blank=True, null=True)
    duration = models.DurationField(blank=True, null=True)
    
    # Error handling
    error_message = models.TextField(blank=True, null=True)
    error_details = models.JSONField(default=dict, blank=True)
    
    # Configuration
    sync_config = models.JSONField(default=dict, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-started_at']
    
    def __str__(self):
        return f"{self.connector.name} - {self.status} ({self.started_at})"
    
    @property
    def success_rate(self):
        if self.records_processed == 0:
            return 0
        return (self.records_synced / self.records_processed) * 100
    
    def save(self, *args, **kwargs):
        if self.completed_at and self.started_at:
            self.duration = self.completed_at - self.started_at
        super().save(*args, **kwargs)


class DataMapping(models.Model):
    """Field mappings between external systems and internal data models"""
    
    MAPPING_TYPES = [
        ('transaction', 'Transaction'),
        ('customer', 'Customer'),
        ('vendor', 'Vendor'),
        ('product', 'Product'),
        ('account', 'Account'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    connector = models.ForeignKey(Connector, on_delete=models.CASCADE, related_name='data_mappings')
    mapping_type = models.CharField(max_length=50, choices=MAPPING_TYPES)
    name = models.CharField(max_length=255)
    
    # Mapping configuration
    source_field = models.CharField(max_length=255)
    target_field = models.CharField(max_length=255)
    transformation = models.JSONField(default=dict, blank=True)
    
    # Validation
    is_required = models.BooleanField(default=False)
    validation_rules = models.JSONField(default=dict, blank=True)
    
    # Metadata
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['mapping_type', 'source_field']
        unique_together = ['connector', 'mapping_type', 'source_field']
    
    def __str__(self):
        return f"{self.connector.name} - {self.source_field} -> {self.target_field}"


class IntegrationWebhook(models.Model):
    """Webhook endpoints for real-time data synchronization"""
    
    HTTP_METHODS = [
        ('POST', 'POST'),
        ('PUT', 'PUT'),
        ('PATCH', 'PATCH'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    connector = models.ForeignKey(Connector, on_delete=models.CASCADE, related_name='webhooks')
    name = models.CharField(max_length=255)
    url = models.URLField()
    method = models.CharField(max_length=10, choices=HTTP_METHODS, default='POST')
    
    # Security
    secret_key = models.CharField(max_length=255, blank=True, null=True)
    headers = models.JSONField(default=dict, blank=True)
    
    # Event configuration
    events = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True)
    
    # Usage tracking
    last_triggered = models.DateTimeField(blank=True, null=True)
    trigger_count = models.BigIntegerField(default=0)
    success_count = models.BigIntegerField(default=0)
    failure_count = models.BigIntegerField(default=0)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.connector.name} - {self.name}"
    
    @property
    def success_rate(self):
        if self.trigger_count == 0:
            return 0
        return (self.success_count / self.trigger_count) * 100


class WebhookLog(models.Model):
    """Log of webhook executions"""
    
    STATUS_CHOICES = [
        ('success', 'Success'),
        ('error', 'Error'),
        ('timeout', 'Timeout'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    webhook = models.ForeignKey(IntegrationWebhook, on_delete=models.CASCADE, related_name='logs')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    
    # Request/Response details
    request_data = models.JSONField(default=dict, blank=True)
    response_data = models.JSONField(default=dict, blank=True)
    response_status = models.IntegerField(blank=True, null=True)
    
    # Timing
    triggered_at = models.DateTimeField()
    completed_at = models.DateTimeField(blank=True, null=True)
    duration = models.DurationField(blank=True, null=True)
    
    # Error handling
    error_message = models.TextField(blank=True, null=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-triggered_at']
    
    def __str__(self):
        return f"{self.webhook.name} - {self.status} ({self.triggered_at})"


class DataImport(models.Model):
    """Data import sessions for file-based imports"""
    
    IMPORT_TYPES = [
        ('csv', 'CSV File'),
        ('excel', 'Excel File'),
        ('pdf', 'PDF File'),
        ('json', 'JSON File'),
    ]
    
    STATUS_CHOICES = [
        ('uploaded', 'Uploaded'),
        ('parsing', 'Parsing'),
        ('parsed', 'Parsed'),
        ('validating', 'Validating'),
        ('validated', 'Validated'),
        ('importing', 'Importing'),
        ('imported', 'Imported'),
        ('error', 'Error'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='data_imports')
    connector = models.ForeignKey(Connector, on_delete=models.CASCADE, related_name='data_imports')
    
    # Import details
    import_type = models.CharField(max_length=20, choices=IMPORT_TYPES)
    filename = models.CharField(max_length=255)
    file_path = models.CharField(max_length=500)
    file_size = models.BigIntegerField()
    mime_type = models.CharField(max_length=100)
    
    # Status and progress
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='uploaded')
    progress_percentage = models.IntegerField(default=0)
    
    # Import statistics
    total_records = models.BigIntegerField(default=0)
    processed_records = models.BigIntegerField(default=0)
    valid_records = models.BigIntegerField(default=0)
    invalid_records = models.BigIntegerField(default=0)
    duplicate_records = models.BigIntegerField(default=0)
    
    # Configuration
    import_config = models.JSONField(default=dict, blank=True)
    field_mappings = models.JSONField(default=dict, blank=True)
    validation_rules = models.JSONField(default=dict, blank=True)
    
    # Error handling
    error_message = models.TextField(blank=True, null=True)
    error_details = models.JSONField(default=dict, blank=True)
    
    # Timing
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    duration = models.DurationField(blank=True, null=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_imports')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.filename} - {self.status}"
    
    @property
    def success_rate(self):
        if self.total_records == 0:
            return 0
        return (self.valid_records / self.total_records) * 100
    
    def save(self, *args, **kwargs):
        if self.completed_at and self.started_at:
            self.duration = self.completed_at - self.started_at
        super().save(*args, **kwargs)


class StagingRecord(models.Model):
    """Staging table for raw imported data before normalization"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('validated', 'Validated'),
        ('normalized', 'Normalized'),
        ('imported', 'Imported'),
        ('error', 'Error'),
        ('duplicate', 'Duplicate'),
        ('skipped', 'Skipped'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='staging_records')
    data_import = models.ForeignKey(DataImport, on_delete=models.CASCADE, related_name='staging_records')
    
    # Raw data
    raw_data = models.JSONField()
    row_number = models.IntegerField()
    
    # Standardized fields
    transaction_date = models.DateField(blank=True, null=True)
    account_code = models.CharField(max_length=100, blank=True, null=True)
    account_name = models.CharField(max_length=255, blank=True, null=True)
    debit_amount = models.DecimalField(max_digits=15, decimal_places=2, blank=True, null=True)
    credit_amount = models.DecimalField(max_digits=15, decimal_places=2, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    tax_code = models.CharField(max_length=50, blank=True, null=True)
    reference = models.CharField(max_length=255, blank=True, null=True)
    
    # Status and validation
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    validation_errors = models.JSONField(default=list, blank=True)
    validation_warnings = models.JSONField(default=list, blank=True)
    
    # Processing
    processed_at = models.DateTimeField(blank=True, null=True)
    normalized_data = models.JSONField(default=dict, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['data_import', 'row_number']
        indexes = [
            models.Index(fields=['tenant', 'data_import', 'status']),
            models.Index(fields=['tenant', 'transaction_date']),
        ]
    
    def __str__(self):
        return f"Row {self.row_number} - {self.status}"
    
    @property
    def has_errors(self):
        return len(self.validation_errors) > 0
    
    @property
    def has_warnings(self):
        return len(self.validation_warnings) > 0
    
    @property
    def net_amount(self):
        """Calculate net amount (debit - credit)"""
        debit = self.debit_amount or 0
        credit = self.credit_amount or 0
        return debit - credit


class OAuthToken(models.Model):
    """OAuth2 tokens for API-based integrations"""
    
    TOKEN_TYPES = [
        ('access', 'Access Token'),
        ('refresh', 'Refresh Token'),
        ('id', 'ID Token'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    connector = models.ForeignKey(Connector, on_delete=models.CASCADE, related_name='oauth_tokens')
    token_type = models.CharField(max_length=20, choices=TOKEN_TYPES)
    
    # Token data (encrypted in practice)
    token_value = models.TextField()
    scope = models.TextField(blank=True, null=True)
    
    # Expiration
    expires_at = models.DateTimeField(blank=True, null=True)
    expires_in = models.IntegerField(blank=True, null=True)  # seconds
    
    # Usage tracking
    last_used = models.DateTimeField(blank=True, null=True)
    usage_count = models.BigIntegerField(default=0)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        unique_together = ['connector', 'token_type']
    
    def __str__(self):
        return f"{self.connector.name} - {self.token_type}"
    
    @property
    def is_expired(self):
        if not self.expires_at:
            return False
        return self.expires_at < timezone.now()
    
    @property
    def is_valid(self):
        return not self.is_expired and self.token_value


class ApiCredential(models.Model):
    """API credentials for external system authentication"""
    
    CREDENTIAL_TYPES = [
        ('api_key', 'API Key'),
        ('oauth2', 'OAuth2'),
        ('basic_auth', 'Basic Authentication'),
        ('bearer_token', 'Bearer Token'),
        ('custom', 'Custom'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    connector = models.ForeignKey(Connector, on_delete=models.CASCADE, related_name='api_credentials')
    credential_type = models.CharField(max_length=20, choices=CREDENTIAL_TYPES)
    
    # Credential data (encrypted in practice)
    client_id = models.CharField(max_length=255, blank=True, null=True)
    client_secret = models.CharField(max_length=500, blank=True, null=True)
    api_key = models.CharField(max_length=500, blank=True, null=True)
    username = models.CharField(max_length=255, blank=True, null=True)
    password = models.CharField(max_length=500, blank=True, null=True)
    
    # OAuth2 specific
    authorization_url = models.URLField(blank=True, null=True)
    token_url = models.URLField(blank=True, null=True)
    redirect_uri = models.URLField(blank=True, null=True)
    scope = models.TextField(blank=True, null=True)
    
    # Additional configuration
    custom_headers = models.JSONField(default=dict, blank=True)
    custom_params = models.JSONField(default=dict, blank=True)
    
    # Security
    is_active = models.BooleanField(default=True)
    last_validated = models.DateTimeField(blank=True, null=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_credentials')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.connector.name} - {self.credential_type}"
    
    def mask_sensitive_data(self):
        """Return a masked version of sensitive data for display"""
        masked = {
            'client_id': self.client_id,
            'client_secret': '***' if self.client_secret else None,
            'api_key': '***' if self.api_key else None,
            'username': self.username,
            'password': '***' if self.password else None,
        }
        return masked


class DataSync(models.Model):
    """Data synchronization sessions"""
    
    SYNC_TYPES = [
        ('full', 'Full Sync'),
        ('incremental', 'Incremental Sync'),
        ('delta', 'Delta Sync'),
        ('manual', 'Manual Sync'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    connector = models.ForeignKey(Connector, on_delete=models.CASCADE, related_name='data_syncs')
    sync_type = models.CharField(max_length=20, choices=SYNC_TYPES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Sync configuration
    sync_config = models.JSONField(default=dict, blank=True)
    filters = models.JSONField(default=dict, blank=True)
    
    # Statistics
    records_fetched = models.BigIntegerField(default=0)
    records_processed = models.BigIntegerField(default=0)
    records_created = models.BigIntegerField(default=0)
    records_updated = models.BigIntegerField(default=0)
    records_deleted = models.BigIntegerField(default=0)
    records_skipped = models.BigIntegerField(default=0)
    records_failed = models.BigIntegerField(default=0)
    
    # Timing
    started_at = models.DateTimeField(blank=True, null=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    duration = models.DurationField(blank=True, null=True)
    
    # Error handling
    error_message = models.TextField(blank=True, null=True)
    error_details = models.JSONField(default=dict, blank=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_syncs')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.connector.name} - {self.sync_type} - {self.status}"
    
    @property
    def success_rate(self):
        if self.records_processed == 0:
            return 0
        successful = self.records_created + self.records_updated
        return (successful / self.records_processed) * 100
    
    def save(self, *args, **kwargs):
        if self.completed_at and self.started_at:
            self.duration = self.completed_at - self.started_at
        super().save(*args, **kwargs)