from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
import uuid
import json

User = get_user_model()


class ComplianceFramework(models.Model):
    """
    Tax compliance frameworks (e.g., SOX, GDPR, etc.)
    """
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('draft', 'Draft'),
    ]
    
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=50, unique=True)
    description = models.TextField()
    version = models.CharField(max_length=20, default='1.0')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    
    # Framework details
    jurisdiction = models.CharField(max_length=100, help_text="Applicable jurisdiction")
    effective_date = models.DateField()
    expiry_date = models.DateField(null=True, blank=True)
    requirements = models.JSONField(default=list, help_text="List of requirements")
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'compliance_frameworks'
        verbose_name = 'Compliance Framework'
        verbose_name_plural = 'Compliance Frameworks'
    
    def __str__(self):
        return f"{self.name} ({self.code})"


class ComplianceWorkflow(models.Model):
    """
    Tax compliance workflows
    """
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='normal')
    
    # Framework and requirements
    framework = models.ForeignKey(ComplianceFramework, on_delete=models.CASCADE, related_name='workflows')
    requirements = models.JSONField(default=list, help_text="Applicable requirements")
    
    # Workflow configuration
    steps = models.JSONField(default=list, help_text="Workflow steps")
    approval_required = models.BooleanField(default=True)
    auto_approve = models.BooleanField(default=False)
    
    # Data and documents
    input_data = models.JSONField(default=dict, help_text="Input data configuration")
    output_format = models.CharField(max_length=50, default='pdf')
    templates = models.JSONField(default=list, help_text="Document templates")
    
    # Assignment and deadlines
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_workflows')
    due_date = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_workflows')
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='compliance_workflows')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'compliance_workflows'
        verbose_name = 'Compliance Workflow'
        verbose_name_plural = 'Compliance Workflows'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.status})"


class ComplianceDocument(models.Model):
    """
    Compliance documents and reports
    """
    DOCUMENT_TYPE_CHOICES = [
        ('tax_return', 'Tax Return'),
        ('audit_report', 'Audit Report'),
        ('compliance_certificate', 'Compliance Certificate'),
        ('regulatory_filing', 'Regulatory Filing'),
        ('internal_report', 'Internal Report'),
        ('other', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('review', 'Under Review'),
        ('approved', 'Approved'),
        ('submitted', 'Submitted'),
        ('rejected', 'Rejected'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    document_type = models.CharField(max_length=50, choices=DOCUMENT_TYPE_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Document details
    description = models.TextField(blank=True)
    file_path = models.CharField(max_length=500, blank=True)
    file_size = models.BigIntegerField(null=True, blank=True)
    mime_type = models.CharField(max_length=100, blank=True)
    
    # Content and metadata
    content = models.JSONField(default=dict, help_text="Document content and data")
    metadata = models.JSONField(default=dict, help_text="Additional metadata")
    
    # Workflow association
    workflow = models.ForeignKey(ComplianceWorkflow, on_delete=models.CASCADE, related_name='documents')
    
    # Versioning
    version = models.CharField(max_length=20, default='1.0')
    is_latest = models.BooleanField(default=True)
    parent_document = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True)
    
    # Approval
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_documents')
    approved_at = models.DateTimeField(null=True, blank=True)
    approval_notes = models.TextField(blank=True)
    
    # Submission
    submitted_at = models.DateTimeField(null=True, blank=True)
    submission_reference = models.CharField(max_length=100, blank=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_documents')
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='compliance_documents')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'compliance_documents'
        verbose_name = 'Compliance Document'
        verbose_name_plural = 'Compliance Documents'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.document_type})"


class ComplianceCheck(models.Model):
    """
    Automated compliance checks
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('passed', 'Passed'),
        ('failed', 'Failed'),
        ('warning', 'Warning'),
        ('error', 'Error'),
    ]
    
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Check configuration
    check_type = models.CharField(max_length=50, help_text="Type of compliance check")
    rules = models.JSONField(default=list, help_text="Check rules and criteria")
    threshold = models.FloatField(default=0.8, help_text="Pass threshold")
    
    # Results
    result_data = models.JSONField(default=dict, help_text="Check results")
    issues_found = models.JSONField(default=list, help_text="Issues identified")
    recommendations = models.JSONField(default=list, help_text="Recommendations")
    
    # Scheduling
    is_scheduled = models.BooleanField(default=False)
    schedule_cron = models.CharField(max_length=100, blank=True, help_text="Cron expression for scheduling")
    last_run = models.DateTimeField(null=True, blank=True)
    next_run = models.DateTimeField(null=True, blank=True)
    
    # Association
    workflow = models.ForeignKey(ComplianceWorkflow, on_delete=models.CASCADE, related_name='checks', null=True, blank=True)
    document = models.ForeignKey(ComplianceDocument, on_delete=models.CASCADE, related_name='checks', null=True, blank=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='compliance_checks')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'compliance_checks'
        verbose_name = 'Compliance Check'
        verbose_name_plural = 'Compliance Checks'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.status})"


class ComplianceAuditLog(models.Model):
    """
    Audit log for compliance activities
    """
    ACTION_CHOICES = [
        ('create', 'Created'),
        ('update', 'Updated'),
        ('delete', 'Deleted'),
        ('approve', 'Approved'),
        ('reject', 'Rejected'),
        ('submit', 'Submitted'),
        ('view', 'Viewed'),
        ('download', 'Downloaded'),
    ]
    
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    resource_type = models.CharField(max_length=50, help_text="Type of resource (workflow, document, etc.)")
    resource_id = models.CharField(max_length=100, help_text="ID of the resource")
    
    # Details
    description = models.TextField()
    old_values = models.JSONField(default=dict, help_text="Previous values")
    new_values = models.JSONField(default=dict, help_text="New values")
    
    # Context
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    
    # Metadata
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='compliance_audit_logs')
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'compliance_audit_logs'
        verbose_name = 'Compliance Audit Log'
        verbose_name_plural = 'Compliance Audit Logs'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.action} {self.resource_type} - {self.created_at}"


class TaxJurisdiction(models.Model):
    """
    Tax jurisdictions and their rules
    """
    JURISDICTION_TYPE_CHOICES = [
        ('country', 'Country'),
        ('state', 'State/Province'),
        ('city', 'City/Municipality'),
        ('special', 'Special Zone'),
    ]
    
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20, unique=True)
    jurisdiction_type = models.CharField(max_length=20, choices=JURISDICTION_TYPE_CHOICES)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children')
    
    # Tax configuration
    currency = models.CharField(max_length=3, default='USD')
    tax_year_start = models.DateField(help_text="Tax year start date")
    filing_deadlines = models.JSONField(default=dict, help_text="Filing deadlines by tax type")
    
    # Rules and rates
    tax_rates = models.JSONField(default=dict, help_text="Tax rates by type and bracket")
    exemptions = models.JSONField(default=list, help_text="Tax exemptions and deductions")
    thresholds = models.JSONField(default=dict, help_text="Tax thresholds and limits")
    
    # Metadata
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'tax_jurisdictions'
        verbose_name = 'Tax Jurisdiction'
        verbose_name_plural = 'Tax Jurisdictions'
    
    def __str__(self):
        return f"{self.name} ({self.code})"


class TaxRule(models.Model):
    """
    Configurable tax rules for different jurisdictions
    """
    RULE_TYPE_CHOICES = [
        ('rate', 'Tax Rate'),
        ('threshold', 'Threshold'),
        ('exemption', 'Exemption'),
        ('deduction', 'Deduction'),
        ('calculation', 'Calculation Rule'),
        ('validation', 'Validation Rule'),
    ]
    
    TAX_TYPE_CHOICES = [
        ('income', 'Income Tax'),
        ('vat', 'VAT'),
        ('gst', 'GST'),
        ('sales', 'Sales Tax'),
        ('payroll', 'Payroll Tax'),
        ('property', 'Property Tax'),
        ('corporate', 'Corporate Tax'),
        ('other', 'Other'),
    ]
    
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    rule_type = models.CharField(max_length=20, choices=RULE_TYPE_CHOICES)
    tax_type = models.CharField(max_length=20, choices=TAX_TYPE_CHOICES)
    
    # Jurisdiction and applicability
    jurisdiction = models.ForeignKey(TaxJurisdiction, on_delete=models.CASCADE, related_name='tax_rules')
    applicable_entities = models.JSONField(default=list, help_text="Entity types this rule applies to")
    
    # Rule configuration
    conditions = models.JSONField(default=dict, help_text="Conditions for rule application")
    calculation_logic = models.JSONField(default=dict, help_text="Calculation logic and formulas")
    parameters = models.JSONField(default=dict, help_text="Rule parameters and values")
    
    # Priority and precedence
    priority = models.IntegerField(default=100, help_text="Rule priority (lower = higher priority)")
    is_active = models.BooleanField(default=True)
    effective_date = models.DateField()
    expiry_date = models.DateField(null=True, blank=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='tax_rules')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'tax_rules'
        verbose_name = 'Tax Rule'
        verbose_name_plural = 'Tax Rules'
        ordering = ['priority', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.jurisdiction.code})"


class TaxReport(models.Model):
    """
    Tax reports and filings
    """
    REPORT_TYPE_CHOICES = [
        ('vat_return', 'VAT Return'),
        ('gst_return', 'GST Return'),
        ('income_tax', 'Income Tax Return'),
        ('payroll_tax', 'Payroll Tax Return'),
        ('corporate_tax', 'Corporate Tax Return'),
        ('sales_tax', 'Sales Tax Return'),
        ('other', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('calculated', 'Calculated'),
        ('reviewed', 'Reviewed'),
        ('approved', 'Approved'),
        ('filed', 'Filed'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    report_type = models.CharField(max_length=20, choices=REPORT_TYPE_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Jurisdiction and period
    jurisdiction = models.ForeignKey(TaxJurisdiction, on_delete=models.CASCADE, related_name='tax_reports')
    reporting_period_start = models.DateField()
    reporting_period_end = models.DateField()
    due_date = models.DateField()
    
    # Report data
    report_data = models.JSONField(default=dict, help_text="Report data and calculations")
    calculations = models.JSONField(default=dict, help_text="Tax calculations and breakdown")
    supporting_documents = models.JSONField(default=list, help_text="Supporting document references")
    
    # Filing information
    filing_reference = models.CharField(max_length=100, blank=True)
    filing_date = models.DateTimeField(null=True, blank=True)
    filing_status = models.CharField(max_length=50, blank=True)
    filing_response = models.JSONField(default=dict, help_text="Response from tax authority")
    
    # Approval and submission
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_tax_reports')
    approved_at = models.DateTimeField(null=True, blank=True)
    submitted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='submitted_tax_reports')
    submitted_at = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_tax_reports')
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='tax_reports')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'tax_reports'
        verbose_name = 'Tax Report'
        verbose_name_plural = 'Tax Reports'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.report_type})"


class TaxCalculation(models.Model):
    """
    Individual tax calculations for reports
    """
    CALCULATION_TYPE_CHOICES = [
        ('tax_liability', 'Tax Liability'),
        ('tax_credit', 'Tax Credit'),
        ('deduction', 'Deduction'),
        ('exemption', 'Exemption'),
        ('penalty', 'Penalty'),
        ('interest', 'Interest'),
        ('other', 'Other'),
    ]
    
    tax_report = models.ForeignKey(TaxReport, on_delete=models.CASCADE, related_name='tax_calculations')
    calculation_type = models.CharField(max_length=20, choices=CALCULATION_TYPE_CHOICES)
    
    # Calculation details
    description = models.CharField(max_length=200)
    base_amount = models.DecimalField(max_digits=15, decimal_places=2, help_text="Base amount for calculation")
    rate = models.DecimalField(max_digits=8, decimal_places=4, help_text="Tax rate or percentage")
    calculated_amount = models.DecimalField(max_digits=15, decimal_places=2, help_text="Calculated tax amount")
    
    # Rule reference
    applied_rule = models.ForeignKey(TaxRule, on_delete=models.SET_NULL, null=True, blank=True)
    calculation_logic = models.JSONField(default=dict, help_text="Calculation logic used")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'tax_calculations'
        verbose_name = 'Tax Calculation'
        verbose_name_plural = 'Tax Calculations'
    
    def __str__(self):
        return f"{self.description}: {self.calculated_amount}"


class TaxRuleEngine(models.Model):
    """
    Tax rule engine configuration and execution
    """
    ENGINE_TYPE_CHOICES = [
        ('country_specific', 'Country-Specific'),
        ('multi_jurisdiction', 'Multi-Jurisdiction'),
        ('custom', 'Custom'),
    ]
    
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    engine_type = models.CharField(max_length=20, choices=ENGINE_TYPE_CHOICES)
    
    # Configuration
    jurisdiction = models.ForeignKey(TaxJurisdiction, on_delete=models.CASCADE, related_name='rule_engines')
    tax_types = models.JSONField(default=list, help_text="Supported tax types")
    rule_set = models.JSONField(default=dict, help_text="Rule set configuration")
    
    # Thresholds and limits
    thresholds = models.JSONField(default=dict, help_text="Configurable thresholds")
    filing_deadlines = models.JSONField(default=dict, help_text="Filing deadlines by tax type")
    
    # Status and versioning
    version = models.CharField(max_length=20, default='1.0')
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='tax_rule_engines')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'tax_rule_engines'
        verbose_name = 'Tax Rule Engine'
        verbose_name_plural = 'Tax Rule Engines'
    
    def __str__(self):
        return f"{self.name} ({self.jurisdiction.code})"


class PreFilingCheck(models.Model):
    """
    Pre-filing compliance checks
    """
    CHECK_TYPE_CHOICES = [
        ('missing_invoices', 'Missing Invoices'),
        ('tax_code_validation', 'Tax Code Validation'),
        ('amount_validation', 'Amount Validation'),
        ('threshold_check', 'Threshold Check'),
        ('deadline_check', 'Deadline Check'),
        ('consistency_check', 'Consistency Check'),
        ('completeness_check', 'Completeness Check'),
    ]
    
    SEVERITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    check_type = models.CharField(max_length=30, choices=CHECK_TYPE_CHOICES)
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default='medium')
    
    # Check configuration
    rule_engine = models.ForeignKey(TaxRuleEngine, on_delete=models.CASCADE, related_name='pre_filing_checks')
    check_rules = models.JSONField(default=list, help_text="Check rules and criteria")
    threshold_config = models.JSONField(default=dict, help_text="Threshold configuration")
    
    # Execution settings
    is_automatic = models.BooleanField(default=True)
    schedule_cron = models.CharField(max_length=100, blank=True)
    last_run = models.DateTimeField(null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    priority = models.IntegerField(default=100)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='pre_filing_checks')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'pre_filing_checks'
        verbose_name = 'Pre-Filing Check'
        verbose_name_plural = 'Pre-Filing Checks'
        ordering = ['priority', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.check_type})"


class PreFilingCheckResult(models.Model):
    """
    Results of pre-filing checks
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('passed', 'Passed'),
        ('failed', 'Failed'),
        ('warning', 'Warning'),
        ('error', 'Error'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    pre_filing_check = models.ForeignKey(PreFilingCheck, on_delete=models.CASCADE, related_name='results')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Execution details
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    execution_time = models.FloatField(null=True, blank=True, help_text="Execution time in seconds")
    
    # Results
    issues_found = models.JSONField(default=list, help_text="Issues identified")
    warnings = models.JSONField(default=list, help_text="Warnings generated")
    recommendations = models.JSONField(default=list, help_text="Recommendations")
    
    # Context
    tax_period_start = models.DateField()
    tax_period_end = models.DateField()
    entity_data = models.JSONField(default=dict, help_text="Entity data used in check")
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='pre_filing_check_results')
    
    class Meta:
        db_table = 'pre_filing_check_results'
        verbose_name = 'Pre-Filing Check Result'
        verbose_name_plural = 'Pre-Filing Check Results'
        ordering = ['-started_at']
    
    def __str__(self):
        return f"{self.check.name} - {self.status} ({self.started_at})"


class TaxCode(models.Model):
    """
    Tax codes for different jurisdictions
    """
    CODE_TYPE_CHOICES = [
        ('vat_rate', 'VAT Rate Code'),
        ('gst_rate', 'GST Rate Code'),
        ('exemption', 'Exemption Code'),
        ('deduction', 'Deduction Code'),
        ('special', 'Special Tax Code'),
        ('other', 'Other'),
    ]
    
    code = models.CharField(max_length=50)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    code_type = models.CharField(max_length=20, choices=CODE_TYPE_CHOICES)
    
    # Jurisdiction and applicability
    jurisdiction = models.ForeignKey(TaxJurisdiction, on_delete=models.CASCADE, related_name='tax_codes')
    applicable_tax_types = models.JSONField(default=list, help_text="Applicable tax types")
    
    # Code configuration
    rate = models.DecimalField(max_digits=8, decimal_places=4, null=True, blank=True, help_text="Tax rate if applicable")
    conditions = models.JSONField(default=dict, help_text="Conditions for code application")
    
    # Status
    is_active = models.BooleanField(default=True)
    effective_date = models.DateField()
    expiry_date = models.DateField(null=True, blank=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='tax_codes')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'tax_codes'
        verbose_name = 'Tax Code'
        verbose_name_plural = 'Tax Codes'
        unique_together = ['code', 'jurisdiction', 'code_type']
        ordering = ['code']
    
    def __str__(self):
        return f"{self.code} - {self.name}"


class AIComplianceReport(models.Model):
    """
    AI-generated compliance reports
    """
    REPORT_TYPE_CHOICES = [
        ('vat_summary', 'VAT Summary'),
        ('gst_summary', 'GST Summary'),
        ('income_tax_estimation', 'Income Tax Estimation'),
        ('filing_checklist', 'Filing Checklist'),
        ('risk_assessment', 'Risk Assessment'),
        ('compliance_scorecard', 'Compliance Scorecard'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    report_type = models.CharField(max_length=30, choices=REPORT_TYPE_CHOICES)
    
    # Report configuration
    jurisdiction = models.ForeignKey(TaxJurisdiction, on_delete=models.CASCADE, related_name='ai_reports')
    tax_period_start = models.DateField()
    tax_period_end = models.DateField()
    
    # AI analysis
    ai_model_used = models.CharField(max_length=100, blank=True)
    confidence_score = models.FloatField(null=True, blank=True, help_text="AI confidence score (0-1)")
    analysis_data = models.JSONField(default=dict, help_text="AI analysis data")
    
    # Report content
    summary = models.JSONField(default=dict, help_text="Report summary")
    detailed_findings = models.JSONField(default=list, help_text="Detailed findings")
    recommendations = models.JSONField(default=list, help_text="Recommendations")
    risk_scores = models.JSONField(default=dict, help_text="Risk scores by category")
    
    # Status
    status = models.CharField(max_length=20, choices=[
        ('generating', 'Generating'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ], default='generating')
    
    # File generation
    report_file_path = models.CharField(max_length=500, blank=True)
    report_format = models.CharField(max_length=10, choices=[
        ('pdf', 'PDF'),
        ('excel', 'Excel'),
        ('json', 'JSON'),
    ], default='pdf')
    
    # Metadata
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='ai_compliance_reports')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'ai_compliance_reports'
        verbose_name = 'AI Compliance Report'
        verbose_name_plural = 'AI Compliance Reports'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.report_type})"


class ComplianceRiskScore(models.Model):
    """
    Risk scores for compliance assessments
    """
    RISK_CATEGORY_CHOICES = [
        ('tax_liability', 'Tax Liability Risk'),
        ('filing_compliance', 'Filing Compliance Risk'),
        ('audit_risk', 'Audit Risk'),
        ('penalty_risk', 'Penalty Risk'),
        ('interest_risk', 'Interest Risk'),
        ('documentation_risk', 'Documentation Risk'),
        ('calculation_risk', 'Calculation Risk'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    entity_id = models.CharField(max_length=100, help_text="Entity identifier")
    risk_category = models.CharField(max_length=30, choices=RISK_CATEGORY_CHOICES)
    risk_score = models.FloatField(help_text="Risk score (0-100)")
    risk_level = models.CharField(max_length=20, choices=[
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ])
    
    # Risk details
    risk_factors = models.JSONField(default=list, help_text="Factors contributing to risk")
    mitigation_actions = models.JSONField(default=list, help_text="Recommended mitigation actions")
    
    # Assessment period
    assessment_period_start = models.DateField()
    assessment_period_end = models.DateField()
    
    # Metadata
    assessed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='compliance_risk_scores')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'compliance_risk_scores'
        verbose_name = 'Compliance Risk Score'
        verbose_name_plural = 'Compliance Risk Scores'
        ordering = ['-risk_score', '-created_at']
    
    def __str__(self):
        return f"{self.entity_id} - {self.risk_category}: {self.risk_score}"


class FilingChecklist(models.Model):
    """
    Filing checklists with AI-generated risk scores
    """
    CHECKLIST_TYPE_CHOICES = [
        ('vat_filing', 'VAT Filing'),
        ('gst_filing', 'GST Filing'),
        ('income_tax_filing', 'Income Tax Filing'),
        ('corporate_tax_filing', 'Corporate Tax Filing'),
        ('payroll_tax_filing', 'Payroll Tax Filing'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    checklist_type = models.CharField(max_length=30, choices=CHECKLIST_TYPE_CHOICES)
    
    # Filing details
    jurisdiction = models.ForeignKey(TaxJurisdiction, on_delete=models.CASCADE, related_name='filing_checklists')
    filing_period_start = models.DateField()
    filing_period_end = models.DateField()
    due_date = models.DateField()
    
    # Checklist items
    checklist_items = models.JSONField(default=list, help_text="Checklist items with status")
    completion_percentage = models.FloatField(default=0.0, help_text="Completion percentage")
    
    # Risk assessment
    overall_risk_score = models.FloatField(null=True, blank=True, help_text="Overall risk score (0-100)")
    risk_factors = models.JSONField(default=list, help_text="Risk factors identified")
    
    # Status
    status = models.CharField(max_length=20, choices=[
        ('draft', 'Draft'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('reviewed', 'Reviewed'),
        ('filed', 'Filed'),
    ], default='draft')
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_filing_checklists')
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_filing_checklists')
    tenant = models.ForeignKey('tenants.Tenant', on_delete=models.CASCADE, related_name='filing_checklists')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'filing_checklists'
        verbose_name = 'Filing Checklist'
        verbose_name_plural = 'Filing Checklists'
        ordering = ['-due_date', '-created_at']
    
    def __str__(self):
        return f"{self.name} - {self.checklist_type}"