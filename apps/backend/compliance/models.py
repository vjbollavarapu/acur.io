"""
Compliance models for tax rules and filings.

Provides models for tax compliance management with tenant isolation.
"""

from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
from datetime import date, datetime, timedelta
import uuid

from core.models import BaseTenantModel


class TaxRule(BaseTenantModel):
    """
    Tax rule model for storing tax regulations and rates.
    
    Manages tax rules by country, jurisdiction, and effective dates
    with AI-powered categorization support.
    """
    
    FILING_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('submitted', 'Submitted'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('under_review', 'Under Review'),
    ]
    
    country_code = models.CharField(
        max_length=2,
        help_text="ISO 3166-1 alpha-2 country code"
    )
    jurisdiction = models.CharField(
        max_length=100,
        help_text="Tax jurisdiction (state, province, region)"
    )
    rule_name = models.CharField(
        max_length=200,
        help_text="Name of the tax rule"
    )
    rate = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        validators=[MinValueValidator(Decimal('0.0000')), MaxValueValidator(Decimal('1.0000'))],
        help_text="Tax rate as decimal (0.0000 to 1.0000)"
    )
    effective_date = models.DateField(
        help_text="Date when the tax rule becomes effective"
    )
    expiry_date = models.DateField(
        blank=True,
        null=True,
        help_text="Date when the tax rule expires (null for permanent rules)"
    )
    
    # Additional fields for enhanced compliance
    rule_type = models.CharField(
        max_length=50,
        default='income_tax',
        help_text="Type of tax rule (income_tax, sales_tax, payroll_tax, etc.)"
    )
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Detailed description of the tax rule"
    )
    minimum_threshold = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Minimum amount threshold for this rule to apply"
    )
    maximum_threshold = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Maximum amount threshold for this rule to apply"
    )
    
    # AI categorization fields
    ai_category = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="AI-determined tax category"
    )
    ai_confidence = models.FloatField(
        blank=True,
        null=True,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="AI confidence score for categorization"
    )
    ai_reasoning = models.TextField(
        blank=True,
        null=True,
        help_text="AI reasoning for categorization"
    )
    
    # Compliance tracking
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this rule is currently active"
    )
    last_updated = models.DateTimeField(
        auto_now=True,
        help_text="Last time this rule was updated"
    )
    
    # Metadata
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional metadata as JSON"
    )
    
    class Meta:
        db_table = 'compliance_taxrule'
        indexes = [
            models.Index(fields=['tenant_id', 'country_code']),
            models.Index(fields=['tenant_id', 'jurisdiction']),
            models.Index(fields=['tenant_id', 'effective_date']),
            models.Index(fields=['tenant_id', 'is_active']),
            models.Index(fields=['tenant_id', 'rule_type']),
        ]
        ordering = ['-effective_date', 'country_code', 'jurisdiction']
        unique_together = ['tenant_id', 'country_code', 'jurisdiction', 'rule_name', 'effective_date']
    
    def __str__(self):
        return f"{self.country_code} - {self.jurisdiction} - {self.rule_name} ({self.rate:.2%})"
    
    def get_absolute_url(self):
        """Get absolute URL for this tax rule."""
        from django.urls import reverse
        return reverse('compliance:taxrule-detail', kwargs={'pk': self.pk})
    
    def is_current(self):
        """Check if this rule is currently effective."""
        today = date.today()
        if not self.is_active:
            return False
        if self.effective_date > today:
            return False
        if self.expiry_date and self.expiry_date < today:
            return False
        return True
    
    def get_rate_percentage(self):
        """Get tax rate as percentage."""
        return float(self.rate * 100)
    
    def applies_to_amount(self, amount):
        """Check if this rule applies to the given amount."""
        if self.minimum_threshold and amount < self.minimum_threshold:
            return False
        if self.maximum_threshold and amount > self.maximum_threshold:
            return False
        return True
    
    def calculate_tax(self, amount):
        """Calculate tax amount for given base amount."""
        if not self.applies_to_amount(amount):
            return Decimal('0.00')
        return amount * self.rate


class TaxFiling(BaseTenantModel):
    """
    Tax filing model for managing tax submissions.
    
    Tracks tax filings with status, amounts, and submission details.
    """
    
    FILING_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('submitted', 'Submitted'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('under_review', 'Under Review'),
        ('amended', 'Amended'),
    ]
    
    period_start = models.DateField(
        help_text="Start date of the tax period"
    )
    period_end = models.DateField(
        help_text="End date of the tax period"
    )
    liability_amount = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Total tax liability amount"
    )
    filing_status = models.CharField(
        max_length=20,
        choices=FILING_STATUS_CHOICES,
        default='pending',
        help_text="Current status of the tax filing"
    )
    submitted_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="When the filing was submitted"
    )
    
    # Additional filing details
    filing_type = models.CharField(
        max_length=50,
        default='regular',
        help_text="Type of filing (regular, amended, extension)"
    )
    tax_year = models.PositiveIntegerField(
        help_text="Tax year for this filing"
    )
    jurisdiction = models.CharField(
        max_length=100,
        help_text="Tax jurisdiction for this filing"
    )
    country_code = models.CharField(
        max_length=2,
        help_text="Country code for this filing"
    )
    
    # Payment information
    payment_amount = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00'),
        help_text="Amount paid with this filing"
    )
    payment_date = models.DateField(
        blank=True,
        null=True,
        help_text="Date of payment"
    )
    payment_method = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="Method of payment"
    )
    
    # Filing details
    filing_reference = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Reference number from tax authority"
    )
    due_date = models.DateField(
        help_text="Due date for this filing"
    )
    extension_date = models.DateField(
        blank=True,
        null=True,
        help_text="Extended due date if applicable"
    )
    
    # Review and approval
    reviewed_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='reviewed_filings',
        help_text="User who reviewed this filing"
    )
    reviewed_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="When this filing was reviewed"
    )
    review_notes = models.TextField(
        blank=True,
        null=True,
        help_text="Notes from review process"
    )
    
    # AI processing
    ai_processed = models.BooleanField(
        default=False,
        help_text="Whether this filing has been processed by AI"
    )
    ai_processed_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="When this filing was processed by AI"
    )
    ai_confidence = models.FloatField(
        blank=True,
        null=True,
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="AI confidence score for categorization"
    )
    ai_reasoning = models.TextField(
        blank=True,
        null=True,
        help_text="AI reasoning for categorization"
    )
    
    # Metadata
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional metadata as JSON"
    )
    
    class Meta:
        db_table = 'compliance_taxfiling'
        indexes = [
            models.Index(fields=['tenant_id', 'country_code']),
            models.Index(fields=['tenant_id', 'jurisdiction']),
            models.Index(fields=['tenant_id', 'filing_status']),
            models.Index(fields=['tenant_id', 'tax_year']),
            models.Index(fields=['tenant_id', 'period_start']),
            models.Index(fields=['tenant_id', 'due_date']),
        ]
        ordering = ['-period_start', '-created_at']
        unique_together = ['tenant_id', 'country_code', 'jurisdiction', 'tax_year', 'period_start']
    
    def __str__(self):
        return f"{self.country_code} - {self.jurisdiction} - {self.tax_year} ({self.filing_status})"
    
    def get_absolute_url(self):
        """Get absolute URL for this tax filing."""
        from django.urls import reverse
        return reverse('compliance:taxfiling-detail', kwargs={'pk': self.pk})
    
    def is_overdue(self):
        """Check if this filing is overdue."""
        if self.filing_status in ['submitted', 'approved']:
            return False
        today = date.today()
        due_date = self.extension_date or self.due_date
        return today > due_date
    
    def is_due_soon(self, days=30):
        """Check if this filing is due within specified days."""
        if self.filing_status in ['submitted', 'approved']:
            return False
        today = date.today()
        due_date = self.extension_date or self.due_date
        return due_date <= today + timedelta(days=days)
    
    def get_balance_due(self):
        """Get remaining balance due."""
        return self.liability_amount - self.payment_amount
    
    def is_fully_paid(self):
        """Check if this filing is fully paid."""
        return self.get_balance_due() <= Decimal('0.00')
    
    def submit(self, user=None):
        """Submit this tax filing."""
        self.filing_status = 'submitted'
        self.submitted_at = datetime.now()
        if user:
            self.updated_by = user
        self.save(update_fields=['filing_status', 'submitted_at', 'updated_by'])
    
    def approve(self, user=None, notes=None):
        """Approve this tax filing."""
        self.filing_status = 'approved'
        self.reviewed_by = user
        self.reviewed_at = datetime.now()
        self.review_notes = notes
        self.save(update_fields=['filing_status', 'reviewed_by', 'reviewed_at', 'review_notes'])
    
    def reject(self, user=None, notes=None):
        """Reject this tax filing."""
        self.filing_status = 'rejected'
        self.reviewed_by = user
        self.reviewed_at = datetime.now()
        self.review_notes = notes
        self.save(update_fields=['filing_status', 'reviewed_by', 'reviewed_at', 'review_notes'])


class TaxCategory(BaseTenantModel):
    """
    Tax category model for AI-powered tax categorization.
    
    Stores tax categories and their rules for automated classification.
    """
    
    name = models.CharField(
        max_length=100,
        help_text="Name of the tax category"
    )
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Description of the tax category"
    )
    category_code = models.CharField(
        max_length=20,
        help_text="Unique code for this category"
    )
    parent_category = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='subcategories',
        help_text="Parent category for hierarchical organization"
    )
    
    # AI categorization rules
    keywords = models.JSONField(
        default=list,
        blank=True,
        help_text="Keywords for AI categorization"
    )
    rules = models.JSONField(
        default=dict,
        blank=True,
        help_text="Rules for AI categorization"
    )
    
    # Tax implications
    is_deductible = models.BooleanField(
        default=False,
        help_text="Whether expenses in this category are deductible"
    )
    tax_rate = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        blank=True,
        null=True,
        help_text="Default tax rate for this category"
    )
    
    # Status
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this category is active"
    )
    
    class Meta:
        db_table = 'compliance_taxcategory'
        indexes = [
            models.Index(fields=['tenant_id', 'category_code']),
            models.Index(fields=['tenant_id', 'is_active']),
            models.Index(fields=['tenant_id', 'parent_category']),
        ]
        ordering = ['name']
        unique_together = ['tenant_id', 'category_code']
    
    def __str__(self):
        return f"{self.name} ({self.category_code})"
    
    def get_absolute_url(self):
        """Get absolute URL for this tax category."""
        from django.urls import reverse
        return reverse('compliance:taxcategory-detail', kwargs={'pk': self.pk})
    
    def get_all_keywords(self):
        """Get all keywords including parent categories."""
        keywords = list(self.keywords)
        if self.parent_category:
            keywords.extend(self.parent_category.get_all_keywords())
        return list(set(keywords))  # Remove duplicates
    
    def is_parent(self):
        """Check if this category has subcategories."""
        return self.subcategories.exists()
    
    def is_child(self):
        """Check if this category has a parent."""
        return self.parent_category is not None


class TrialBalance(BaseTenantModel):
    """
    Trial Balance model for storing account balances.
    
    Represents trial balance data with debit and credit amounts
    for financial reporting and compliance purposes.
    """
    
    as_of = models.DateField(
        help_text="Date as of which the trial balance is prepared"
    )
    account_code = models.CharField(
        max_length=50,
        help_text="Chart of accounts code"
    )
    account_name = models.CharField(
        max_length=200,
        help_text="Name of the account"
    )
    debit = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal('0.00'),
        help_text="Debit amount"
    )
    credit = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal('0.00'),
        help_text="Credit amount"
    )
    
    class Meta:
        db_table = 'compliance_trialbalance'
        indexes = [
            models.Index(fields=['tenant_id', 'as_of']),
            models.Index(fields=['tenant_id', 'account_code']),
            models.Index(fields=['tenant_id', 'account_name']),
        ]
        ordering = ['as_of', 'account_code']
        unique_together = ['tenant_id', 'as_of', 'account_code']
    
    def __str__(self):
        return f"{self.account_code} - {self.account_name} ({self.as_of})"
    
    def get_balance(self):
        """Get the net balance (debit - credit)."""
        return self.debit - self.credit
    
    def is_debit_balance(self):
        """Check if this account has a debit balance."""
        return self.get_balance() > 0
    
    def is_credit_balance(self):
        """Check if this account has a credit balance."""
        return self.get_balance() < 0
    
    def is_zero_balance(self):
        """Check if this account has a zero balance."""
        return self.get_balance() == 0


class FinancialReport(BaseTenantModel):
    """
    Financial Report model for storing financial statements.
    
    Stores balance sheet, profit & loss, and other financial reports
    with structured JSON data for compliance and reporting.
    """
    
    REPORT_TYPE_CHOICES = [
        ('BalanceSheet', 'Balance Sheet'),
        ('ProfitLoss', 'Profit & Loss'),
        ('CashFlow', 'Cash Flow Statement'),
        ('TrialBalance', 'Trial Balance'),
        ('GeneralLedger', 'General Ledger'),
    ]
    
    report_type = models.CharField(
        max_length=50,
        choices=REPORT_TYPE_CHOICES,
        help_text="Type of financial report"
    )
    as_of = models.DateField(
        help_text="Date as of which the report is prepared"
    )
    data = models.JSONField(
        default=dict,
        help_text="Structured financial data as JSON"
    )
    
    # Additional metadata
    title = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        help_text="Title of the financial report"
    )
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Description of the financial report"
    )
    currency = models.CharField(
        max_length=3,
        default='USD',
        help_text="Currency code for the report"
    )
    is_final = models.BooleanField(
        default=False,
        help_text="Whether this is the final version of the report"
    )
    
    # Audit fields
    prepared_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='prepared_reports',
        help_text="User who prepared this report"
    )
    reviewed_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='reviewed_financial_reports',
        help_text="User who reviewed this report"
    )
    reviewed_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="When this report was reviewed"
    )
    
    class Meta:
        db_table = 'compliance_financialreport'
        indexes = [
            models.Index(fields=['tenant_id', 'report_type']),
            models.Index(fields=['tenant_id', 'as_of']),
            models.Index(fields=['tenant_id', 'is_final']),
        ]
        ordering = ['-as_of', 'report_type']
        unique_together = ['tenant_id', 'report_type', 'as_of']
    
    def __str__(self):
        return f"{self.get_report_type_display()} - {self.as_of}"
    
    def get_absolute_url(self):
        """Get absolute URL for this financial report."""
        from django.urls import reverse
        return reverse('compliance:financialreport-detail', kwargs={'pk': self.pk})
    
    def get_total_assets(self):
        """Get total assets from balance sheet data."""
        if self.report_type == 'BalanceSheet' and 'assets' in self.data:
            return sum(item.get('amount', 0) for item in self.data['assets'])
        return 0
    
    def get_total_liabilities(self):
        """Get total liabilities from balance sheet data."""
        if self.report_type == 'BalanceSheet' and 'liabilities' in self.data:
            return sum(item.get('amount', 0) for item in self.data['liabilities'])
        return 0
    
    def get_net_income(self):
        """Get net income from profit & loss data."""
        if self.report_type == 'ProfitLoss' and 'net_income' in self.data:
            return self.data['net_income']
        return 0
    
    def is_balanced(self):
        """Check if balance sheet is balanced (assets = liabilities + equity)."""
        if self.report_type == 'BalanceSheet':
            assets = self.get_total_assets()
            liabilities = self.get_total_liabilities()
            equity = sum(item.get('amount', 0) for item in self.data.get('equity', []))
            return abs(assets - (liabilities + equity)) < 0.01  # Allow for small rounding differences
        return True
    
    def mark_as_final(self, user=None):
        """Mark this report as final."""
        self.is_final = True
        if user:
            self.updated_by = user
        self.save(update_fields=['is_final', 'updated_by'])
    
    def review(self, user=None):
        """Mark this report as reviewed."""
        from django.utils import timezone
        self.reviewed_by = user
        self.reviewed_at = timezone.now()
        if user:
            self.updated_by = user
        self.save(update_fields=['reviewed_by', 'reviewed_at', 'updated_by'])


class ComplianceResult(BaseTenantModel):
    """
    Compliance Result model for storing tax analysis results.
    
    Stores results from AI-powered tax compliance analysis including
    summary metrics, confidence scores, and analysis remarks.
    """
    
    report_date = models.DateField(
        help_text="Date of the compliance analysis report"
    )
    summary = models.JSONField(
        default=dict,
        help_text="Summary of compliance analysis results as JSON"
    )
    confidence_score = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="Confidence score for the analysis (0.0 to 1.0)"
    )
    remarks = models.TextField(
        blank=True,
        null=True,
        help_text="Additional remarks or notes about the analysis"
    )
    
    # Analysis metadata
    analysis_type = models.CharField(
        max_length=50,
        default='tax_compliance',
        help_text="Type of compliance analysis performed"
    )
    ai_engine_version = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        help_text="Version of AI engine used for analysis"
    )
    processing_time = models.DurationField(
        blank=True,
        null=True,
        help_text="Time taken to process the analysis"
    )
    
    # Status tracking
    is_reviewed = models.BooleanField(
        default=False,
        help_text="Whether this result has been reviewed by a human"
    )
    reviewed_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='reviewed_compliance_results',
        help_text="User who reviewed this result"
    )
    reviewed_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="When this result was reviewed"
    )
    review_notes = models.TextField(
        blank=True,
        null=True,
        help_text="Notes from the review process"
    )
    
    # Additional metadata
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional metadata as JSON"
    )
    
    class Meta:
        db_table = 'compliance_complianceresult'
        indexes = [
            models.Index(fields=['tenant_id', 'report_date']),
            models.Index(fields=['tenant_id', 'analysis_type']),
            models.Index(fields=['tenant_id', 'confidence_score']),
            models.Index(fields=['tenant_id', 'is_reviewed']),
        ]
        ordering = ['-report_date', '-created_at']
        unique_together = ['tenant_id', 'report_date', 'analysis_type']
    
    def __str__(self):
        return f"Compliance Result - {self.report_date} ({self.confidence_score:.2%})"
    
    def get_absolute_url(self):
        """Get absolute URL for this compliance result."""
        from django.urls import reverse
        return reverse('compliance:complianceresult-detail', kwargs={'pk': self.pk})
    
    def get_summary_metrics(self):
        """Get summary metrics from the analysis."""
        return self.summary.get('compliance_summary', [])
    
    def get_estimated_gst(self):
        """Get estimated GST payable from the analysis."""
        metrics = self.get_summary_metrics()
        for metric in metrics:
            if metric.get('metric') == 'Estimated GST Payable':
                return metric.get('value', 0)
        return 0
    
    def has_anomalies(self):
        """Check if the analysis detected any anomalies."""
        metrics = self.get_summary_metrics()
        for metric in metrics:
            if metric.get('metric') != 'Estimated GST Payable':
                return True
        return False
    
    def get_anomalies(self):
        """Get list of detected anomalies."""
        metrics = self.get_summary_metrics()
        anomalies = []
        for metric in metrics:
            if metric.get('metric') != 'Estimated GST Payable':
                anomalies.append(metric)
        return anomalies
    
    def is_high_confidence(self):
        """Check if this result has high confidence (>= 0.8)."""
        return self.confidence_score >= 0.8
    
    def is_medium_confidence(self):
        """Check if this result has medium confidence (0.5 to 0.8)."""
        return 0.5 <= self.confidence_score < 0.8
    
    def is_low_confidence(self):
        """Check if this result has low confidence (< 0.5)."""
        return self.confidence_score < 0.5
    
    def mark_as_reviewed(self, user=None, notes=None):
        """Mark this result as reviewed."""
        self.is_reviewed = True
        self.reviewed_by = user
        self.reviewed_at = datetime.now()
        self.review_notes = notes
        if user:
            self.updated_by = user
        self.save(update_fields=['is_reviewed', 'reviewed_by', 'reviewed_at', 'review_notes', 'updated_by'])


class ForecastResult(BaseTenantModel):
    """
    Tax forecast result model.
    
    Stores tax liability forecasts generated by AI analysis of historical data.
    """
    
    report_date = models.DateField(
        auto_now_add=True,
        help_text="Date when the forecast was generated"
    )
    forecast_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        help_text="Predicted tax liability amount"
    )
    ma3 = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        help_text="3-month moving average"
    )
    ma6 = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        help_text="6-month moving average"
    )
    confidence_score = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)],
        help_text="Confidence score for the forecast (0.0 to 1.0)"
    )
    reasoning = models.TextField(
        help_text="Explanation of the forecasting methodology"
    )
    
    class Meta:
        db_table = 'compliance_forecastresult'
        indexes = [
            models.Index(fields=['tenant_id', 'report_date']),
            models.Index(fields=['tenant_id', 'confidence_score']),
        ]
        ordering = ['-report_date', '-created_at']
    
    def __str__(self):
        return f"Tax Forecast - {self.report_date} (${self.forecast_amount})"
    
    def get_absolute_url(self):
        """Get absolute URL for this forecast result."""
        from django.urls import reverse
        return reverse('compliance:forecastresult-detail', kwargs={'pk': self.pk})
    
    def is_high_confidence(self):
        """Check if this forecast has high confidence (>= 0.8)."""
        return self.confidence_score >= 0.8
    
    def is_medium_confidence(self):
        """Check if this forecast has medium confidence (0.5 to 0.8)."""
        return 0.5 <= self.confidence_score < 0.8
    
    def is_low_confidence(self):
        """Check if this forecast has low confidence (< 0.5)."""
        return self.confidence_score < 0.5