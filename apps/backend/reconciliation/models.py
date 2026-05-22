"""
Reconciliation models for transaction matching and AI-powered reconciliation.

Provides models for transactions and match results with tenant isolation.
"""

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
import uuid

from core.models import BaseTenantModel


class Transaction(BaseTenantModel):
    """
    Transaction model for storing financial transactions from various sources.
    
    Supports bank transactions, invoices, receipts, and payroll data
    with AI-powered matching capabilities.
    """
    
    SOURCE_CHOICES = [
        ('BANK', 'Bank Transaction'),
        ('INVOICE', 'Invoice'),
        ('RECEIPT', 'Receipt'),
        ('PAYROLL', 'Payroll'),
    ]
    
    STATUS_CHOICES = [
        ('unmatched', 'Unmatched'),
        ('matched', 'Matched'),
        ('review', 'Under Review'),
        ('rejected', 'Rejected'),
        ('pending', 'Pending'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source = models.CharField(
        max_length=20,
        choices=SOURCE_CHOICES,
        help_text="Source of the transaction"
    )
    reference_no = models.CharField(
        max_length=100,
        help_text="Reference number from the source system"
    )
    amount = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        help_text="Transaction amount"
    )
    currency = models.CharField(
        max_length=3,
        default='USD',
        help_text="Currency code (ISO 4217)"
    )
    txn_date = models.DateField(
        help_text="Transaction date"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='unmatched',
        help_text="Current status of the transaction"
    )
    
    # Additional fields for enhanced matching
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Transaction description"
    )
    counterparty = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        help_text="Counterparty name"
    )
    account_number = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Account number"
    )
    external_id = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="External system ID"
    )
    
    # AI processing fields
    ai_processed = models.BooleanField(
        default=False,
        help_text="Whether this transaction has been processed by AI"
    )
    ai_confidence = models.FloatField(
        blank=True,
        null=True,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="AI confidence score (0.0 to 1.0)"
    )
    ai_reasoning = models.TextField(
        blank=True,
        null=True,
        help_text="AI reasoning for classification or matching"
    )
    
    # Metadata
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional metadata as JSON"
    )
    
    class Meta:
        db_table = 'reconciliation_transaction'
        indexes = [
            models.Index(fields=['tenant_id', 'source']),
            models.Index(fields=['tenant_id', 'status']),
            models.Index(fields=['tenant_id', 'txn_date']),
            models.Index(fields=['tenant_id', 'amount']),
            models.Index(fields=['tenant_id', 'reference_no']),
        ]
        ordering = ['-txn_date', '-created_at']
    
    def __str__(self):
        return f"{self.source} - {self.reference_no} - {self.amount} {self.currency}"
    
    def get_absolute_url(self):
        """Get absolute URL for this transaction."""
        from django.urls import reverse
        return reverse('reconciliation:transaction-detail', kwargs={'pk': self.pk})
    
    def is_matched(self):
        """Check if transaction is matched."""
        return self.status == 'matched'
    
    def is_ai_processed(self):
        """Check if transaction has been processed by AI."""
        return self.ai_processed
    
    def get_match_results(self):
        """Get all match results for this transaction."""
        return self.match_results.all()
    
    def get_best_match(self):
        """Get the best match result for this transaction."""
        return self.match_results.filter(status='matched').order_by('-confidence_score').first()


class MatchResult(BaseTenantModel):
    """
    Match result model for storing AI-powered transaction matches.
    
    Links transactions with their matches and stores AI reasoning.
    """
    
    STATUS_CHOICES = [
        ('MATCHED', 'Matched'),
        ('REVIEW', 'Under Review'),
        ('REJECTED', 'Rejected'),
    ]
    
    transaction = models.ForeignKey(
        Transaction,
        on_delete=models.CASCADE,
        related_name='match_results',
        help_text="Transaction being matched"
    )
    matched_to = models.CharField(
        max_length=200,
        help_text="ID or reference of the matched transaction/document"
    )
    confidence_score = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="AI confidence score for this match (0.0 to 1.0)"
    )
    ai_reasoning = models.TextField(
        help_text="AI reasoning for this match"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='REVIEW',
        help_text="Status of this match result"
    )
    
    # Additional match details
    match_type = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Type of match (exact, fuzzy, ai_suggested, etc.)"
    )
    matching_criteria = models.JSONField(
        default=dict,
        blank=True,
        help_text="Criteria used for matching as JSON"
    )
    amount_difference = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Difference in amounts between matched transactions"
    )
    date_difference = models.IntegerField(
        blank=True,
        null=True,
        help_text="Difference in days between transaction dates"
    )
    
    # Review fields
    reviewed_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='reviewed_matches',
        help_text="User who reviewed this match"
    )
    reviewed_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="When this match was reviewed"
    )
    review_notes = models.TextField(
        blank=True,
        null=True,
        help_text="Notes from manual review"
    )
    
    # Metadata
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional metadata as JSON"
    )
    
    class Meta:
        db_table = 'reconciliation_matchresult'
        indexes = [
            models.Index(fields=['tenant_id', 'transaction']),
            models.Index(fields=['tenant_id', 'status']),
            models.Index(fields=['tenant_id', 'confidence_score']),
            models.Index(fields=['tenant_id', 'match_type']),
        ]
        ordering = ['-confidence_score', '-created_at']
        unique_together = ['tenant_id', 'transaction', 'matched_to']
    
    def __str__(self):
        return f"Match: {self.transaction.reference_no} -> {self.matched_to} ({self.confidence_score:.2f})"
    
    def get_absolute_url(self):
        """Get absolute URL for this match result."""
        from django.urls import reverse
        return reverse('reconciliation:matchresult-detail', kwargs={'pk': self.pk})
    
    def is_high_confidence(self):
        """Check if this is a high confidence match."""
        return self.confidence_score >= 0.8
    
    def is_medium_confidence(self):
        """Check if this is a medium confidence match."""
        return 0.5 <= self.confidence_score < 0.8
    
    def is_low_confidence(self):
        """Check if this is a low confidence match."""
        return self.confidence_score < 0.5
    
    def approve(self, user=None, notes=None):
        """Approve this match result."""
        self.status = 'MATCHED'
        self.reviewed_by = user
        self.reviewed_at = models.DateTimeField(auto_now=True)
        self.review_notes = notes
        self.save()
        
        # Update transaction status
        self.transaction.status = 'matched'
        self.transaction.save()
    
    def reject(self, user=None, notes=None):
        """Reject this match result."""
        self.status = 'REJECTED'
        self.reviewed_by = user
        self.reviewed_at = models.DateTimeField(auto_now=True)
        self.review_notes = notes
        self.save()
    
    def get_confidence_level(self):
        """Get confidence level as string."""
        if self.is_high_confidence():
            return 'high'
        elif self.is_medium_confidence():
            return 'medium'
        else:
            return 'low'


class ReconciliationBatch(BaseTenantModel):
    """
    Batch model for tracking reconciliation operations.
    
    Groups transactions and match results for batch processing.
    """
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    name = models.CharField(
        max_length=200,
        help_text="Name of the reconciliation batch"
    )
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Description of the batch"
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        help_text="Current status of the batch"
    )
    
    # Batch statistics
    total_transactions = models.PositiveIntegerField(
        default=0,
        help_text="Total number of transactions in this batch"
    )
    matched_transactions = models.PositiveIntegerField(
        default=0,
        help_text="Number of matched transactions"
    )
    unmatched_transactions = models.PositiveIntegerField(
        default=0,
        help_text="Number of unmatched transactions"
    )
    ai_matches = models.PositiveIntegerField(
        default=0,
        help_text="Number of AI-generated matches"
    )
    manual_matches = models.PositiveIntegerField(
        default=0,
        help_text="Number of manual matches"
    )
    
    # Processing details
    started_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="When batch processing started"
    )
    completed_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="When batch processing completed"
    )
    processing_time = models.DurationField(
        blank=True,
        null=True,
        help_text="Total processing time"
    )
    
    # Results
    processing_log = models.TextField(
        blank=True,
        null=True,
        help_text="Processing log"
    )
    error_log = models.TextField(
        blank=True,
        null=True,
        help_text="Error log if processing failed"
    )
    
    class Meta:
        db_table = 'reconciliation_batch'
        indexes = [
            models.Index(fields=['tenant_id', 'status']),
            models.Index(fields=['tenant_id', 'created_at']),
        ]
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Batch: {self.name} ({self.status})"
    
    def get_absolute_url(self):
        """Get absolute URL for this batch."""
        from django.urls import reverse
        return reverse('reconciliation:batch-detail', kwargs={'pk': self.pk})
    
    def get_transactions(self):
        """Get all transactions in this batch."""
        return Transaction.objects.filter(
            tenant_id=self.tenant_id,
            metadata__batch_id=self.id
        )
    
    def get_match_results(self):
        """Get all match results for this batch."""
        return MatchResult.objects.filter(
            tenant_id=self.tenant_id,
            transaction__metadata__batch_id=self.id
        )
    
    def calculate_statistics(self):
        """Calculate and update batch statistics."""
        transactions = self.get_transactions()
        match_results = self.get_match_results()
        
        self.total_transactions = transactions.count()
        self.matched_transactions = transactions.filter(status='matched').count()
        self.unmatched_transactions = transactions.filter(status='unmatched').count()
        self.ai_matches = match_results.filter(match_type__icontains='ai').count()
        self.manual_matches = match_results.filter(match_type='manual').count()
        
        self.save()
    
    def is_completed(self):
        """Check if batch is completed."""
        return self.status == 'completed'
    
    def is_processing(self):
        """Check if batch is currently processing."""
        return self.status == 'processing'

# reconciliation/models.py
class ReviewQueue(BaseTenantModel):
    """
    Review queue model for storing transactions that need to be reviewed.
    """
    match = models.ForeignKey('reconciliation.MatchResult', on_delete=models.CASCADE, related_name='review_queue')
    reviewer = models.ForeignKey('accounts.User', null=True, on_delete=models.SET_NULL, related_name='review_queue')
    decision = models.CharField(max_length=8, choices=[("APPROVE","APPROVE"),("REJECT","REJECT"),("PENDING","PENDING")], default="PENDING")

    class Meta:
        db_table = 'reconciliation_reviewqueue' 
        indexes = [
            models.Index(fields=['tenant_id', 'match']),
            models.Index(fields=['tenant_id', 'reviewer']),
            models.Index(fields=['tenant_id', 'decision']),
        ]
        ordering = ['-created_at']


class BankTransaction(BaseTenantModel):
    """
    Bank transaction model for storing bank statement transactions.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    date = models.DateField()
    reference_no = models.CharField(max_length=128)
    description = models.TextField(blank=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=5, default="USD")
    source = models.CharField(max_length=50, default="BANK")
    account_name = models.CharField(max_length=128, blank=True)
    
    # Override the related_name for audit fields to avoid conflicts
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reconciliation_banktransaction_created',
        help_text="User who created this record"
    )
    updated_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reconciliation_banktransaction_updated',
        help_text="User who last updated this record"
    )
    deleted_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reconciliation_banktransaction_deleted',
        help_text="User who deleted this record"
    )

    class Meta:
        db_table = 'reconciliation_banktransaction'
        indexes = [
            models.Index(fields=['tenant_id', 'date']),
            models.Index(fields=['tenant_id', 'reference_no']),
            models.Index(fields=['tenant_id', 'amount']),
        ]
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"Bank Transaction: {self.reference_no} - {self.amount} {self.currency}"


class Bill(BaseTenantModel):
    """
    Bill model for storing vendor bills and invoices.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    bill_no = models.CharField(max_length=128)
    vendor = models.CharField(max_length=128)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    due_date = models.DateField()
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, default="unpaid")
    
    # Override the related_name for audit fields to avoid conflicts
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reconciliation_bill_created',
        help_text="User who created this record"
    )
    updated_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reconciliation_bill_updated',
        help_text="User who last updated this record"
    )
    deleted_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reconciliation_bill_deleted',
        help_text="User who deleted this record"
    )

    class Meta:
        db_table = 'reconciliation_bill'
        indexes = [
            models.Index(fields=['tenant_id', 'due_date']),
            models.Index(fields=['tenant_id', 'vendor']),
            models.Index(fields=['tenant_id', 'status']),
        ]
        ordering = ['-due_date', '-created_at']

    def __str__(self):
        return f"Bill: {self.bill_no} - {self.vendor} - {self.amount}"


class Invoice(BaseTenantModel):
    """
    Invoice model for storing customer invoices.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    invoice_no = models.CharField(max_length=128)
    customer = models.CharField(max_length=128)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    issue_date = models.DateField()
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, default="unpaid")
    
    # Override the related_name for audit fields to avoid conflicts
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reconciliation_invoice_created',
        help_text="User who created this record"
    )
    updated_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reconciliation_invoice_updated',
        help_text="User who last updated this record"
    )
    deleted_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reconciliation_invoice_deleted',
        help_text="User who deleted this record"
    )

    class Meta:
        db_table = 'reconciliation_invoice'
        indexes = [
            models.Index(fields=['tenant_id', 'issue_date']),
            models.Index(fields=['tenant_id', 'customer']),
            models.Index(fields=['tenant_id', 'status']),
        ]
        ordering = ['-issue_date', '-created_at']

    def __str__(self):
        return f"Invoice: {self.invoice_no} - {self.customer} - {self.amount}"


class ReconciliationRun(BaseTenantModel):
    """
    Model for storing reconciliation run results.
    
    Stores the results of reconciliation runs including input data and AI results.
    """
    SOURCE_CHOICES = [
        ('AI_ENGINE', 'AI Engine'),
        ('MANUAL', 'Manual'),
        ('SCHEDULED', 'Scheduled'),
    ]
    
    source = models.CharField(
        max_length=20,
        choices=SOURCE_CHOICES,
        default='AI_ENGINE',
        help_text="Source of the reconciliation run"
    )
    payload = models.JSONField(
        default=dict,
        help_text="Input data sent to reconciliation service"
    )
    result = models.JSONField(
        default=dict,
        help_text="Results returned from reconciliation service"
    )
    run_date = models.DateTimeField(
        auto_now_add=True,
        help_text="When the reconciliation was run"
    )
    
    # Run statistics
    total_bank_transactions = models.PositiveIntegerField(
        default=0,
        help_text="Total number of bank transactions processed"
    )
    total_invoices = models.PositiveIntegerField(
        default=0,
        help_text="Total number of invoices processed"
    )
    total_bills = models.PositiveIntegerField(
        default=0,
        help_text="Total number of bills processed"
    )
    matches_found = models.PositiveIntegerField(
        default=0,
        help_text="Number of matches found"
    )
    match_rate = models.FloatField(
        default=0.0,
        help_text="Match rate as percentage"
    )
    
    # Processing details
    processing_time = models.DurationField(
        blank=True,
        null=True,
        help_text="Time taken to process the reconciliation"
    )
    ai_engine_url = models.URLField(
        blank=True,
        null=True,
        help_text="URL of the AI engine used"
    )
    
    class Meta:
        db_table = 'reconciliation_reconciliationrun'
        indexes = [
            models.Index(fields=['tenant_id', 'run_date']),
            models.Index(fields=['tenant_id', 'source']),
            models.Index(fields=['tenant_id', 'match_rate']),
        ]
        ordering = ['-run_date']
    
    def __str__(self):
        return f"Reconciliation Run: {self.source} - {self.run_date.strftime('%Y-%m-%d %H:%M')} - {self.match_rate:.1f}%"
    
    def get_summary(self):
        """Get a summary of the reconciliation run."""
        return {
            'run_id': str(self.id),
            'source': self.source,
            'run_date': self.run_date.isoformat(),
            'total_bank_transactions': self.total_bank_transactions,
            'total_invoices': self.total_invoices,
            'total_bills': self.total_bills,
            'matches_found': self.matches_found,
            'match_rate': self.match_rate,
            'processing_time': str(self.processing_time) if self.processing_time else None,
        }
