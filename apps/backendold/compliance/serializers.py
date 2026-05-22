"""
Compliance Serializers

Serializers for compliance models and API responses.
"""

from rest_framework import serializers
from django.utils import timezone
from .models import (
    TaxJurisdiction, TaxRule, TaxReport, TaxCalculation,
    ComplianceCheck, ComplianceWorkflow, ComplianceDocument,
    ComplianceFramework, ComplianceAuditLog, TaxRuleEngine,
    PreFilingCheck, PreFilingCheckResult, TaxCode,
    AIComplianceReport, ComplianceRiskScore, FilingChecklist
)


class TaxJurisdictionSerializer(serializers.ModelSerializer):
    """Serializer for tax jurisdictions"""
    jurisdiction_type_display = serializers.CharField(source='get_jurisdiction_type_display', read_only=True)
    supported_tax_types = serializers.SerializerMethodField()
    
    class Meta:
        model = TaxJurisdiction
        fields = [
            'id', 'name', 'code', 'jurisdiction_type', 'jurisdiction_type_display',
            'parent', 'currency', 'tax_year_start', 'filing_deadlines',
            'tax_rates', 'exemptions', 'thresholds', 'is_active',
            'supported_tax_types', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_supported_tax_types(self, obj):
        """Get list of supported tax types for this jurisdiction"""
        return list(obj.tax_rates.keys()) if obj.tax_rates else []


class TaxRuleSerializer(serializers.ModelSerializer):
    """Serializer for tax rules"""
    rule_type_display = serializers.CharField(source='get_rule_type_display', read_only=True)
    tax_type_display = serializers.CharField(source='get_tax_type_display', read_only=True)
    jurisdiction_name = serializers.CharField(source='jurisdiction.name', read_only=True)
    created_by_email = serializers.CharField(source='created_by.email', read_only=True)
    
    class Meta:
        model = TaxRule
        fields = [
            'id', 'name', 'description', 'rule_type', 'rule_type_display',
            'tax_type', 'tax_type_display', 'jurisdiction', 'jurisdiction_name',
            'applicable_entities', 'conditions', 'calculation_logic',
            'parameters', 'priority', 'is_active', 'effective_date',
            'expiry_date', 'created_by_email', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class TaxCalculationSerializer(serializers.ModelSerializer):
    """Serializer for tax calculations"""
    calculation_type_display = serializers.CharField(source='get_calculation_type_display', read_only=True)
    applied_rule_name = serializers.CharField(source='applied_rule.name', read_only=True)
    
    class Meta:
        model = TaxCalculation
        fields = [
            'id', 'calculation_type', 'calculation_type_display',
            'description', 'base_amount', 'rate', 'calculated_amount',
            'applied_rule', 'applied_rule_name', 'calculation_logic',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class TaxReportSerializer(serializers.ModelSerializer):
    """Serializer for tax reports"""
    report_type_display = serializers.CharField(source='get_report_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    jurisdiction_name = serializers.CharField(source='jurisdiction.name', read_only=True)
    created_by_email = serializers.CharField(source='created_by.email', read_only=True)
    approved_by_email = serializers.CharField(source='approved_by.email', read_only=True)
    submitted_by_email = serializers.CharField(source='submitted_by.email', read_only=True)
    calculations_count = serializers.SerializerMethodField()
    total_tax_liability = serializers.SerializerMethodField()
    
    class Meta:
        model = TaxReport
        fields = [
            'id', 'name', 'report_type', 'report_type_display', 'status',
            'status_display', 'jurisdiction', 'jurisdiction_name',
            'reporting_period_start', 'reporting_period_end', 'due_date',
            'report_data', 'calculations', 'supporting_documents',
            'filing_reference', 'filing_date', 'filing_status',
            'filing_response', 'approved_by_email', 'approved_at',
            'submitted_by_email', 'submitted_at', 'created_by_email',
            'calculations_count', 'total_tax_liability', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'approved_at', 'submitted_at']
    
    def get_calculations_count(self, obj):
        """Get count of calculations"""
        return obj.calculations.count()
    
    def get_total_tax_liability(self, obj):
        """Get total tax liability"""
        from django.db.models import Sum
        total = obj.calculations.filter(
            calculation_type='tax_liability'
        ).aggregate(
            total=Sum('calculated_amount')
        )['total']
        return float(total) if total else 0.0


class ComplianceCheckSerializer(serializers.ModelSerializer):
    """Serializer for compliance checks"""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    created_by_email = serializers.CharField(source='created_by.email', read_only=True)
    compliance_score = serializers.SerializerMethodField()
    issues_count = serializers.SerializerMethodField()
    recommendations_count = serializers.SerializerMethodField()
    
    class Meta:
        model = ComplianceCheck
        fields = [
            'id', 'name', 'description', 'status', 'status_display',
            'check_type', 'rules', 'threshold', 'result_data',
            'issues_found', 'recommendations', 'is_scheduled',
            'schedule_cron', 'last_run', 'next_run', 'created_by_email',
            'compliance_score', 'issues_count', 'recommendations_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'last_run']
    
    def get_compliance_score(self, obj):
        """Calculate compliance score"""
        if obj.result_data and 'compliance_score' in obj.result_data:
            return obj.result_data['compliance_score']
        return 0.0
    
    def get_issues_count(self, obj):
        """Get count of issues found"""
        return len(obj.issues_found) if obj.issues_found else 0
    
    def get_recommendations_count(self, obj):
        """Get count of recommendations"""
        return len(obj.recommendations) if obj.recommendations else 0


class ComplianceWorkflowSerializer(serializers.ModelSerializer):
    """Serializer for compliance workflows"""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    priority_display = serializers.CharField(source='get_priority_display', read_only=True)
    framework_name = serializers.CharField(source='framework.name', read_only=True)
    assigned_to_email = serializers.CharField(source='assigned_to.email', read_only=True)
    created_by_email = serializers.CharField(source='created_by.email', read_only=True)
    
    class Meta:
        model = ComplianceWorkflow
        fields = [
            'id', 'name', 'description', 'status', 'status_display',
            'priority', 'priority_display', 'framework', 'framework_name',
            'requirements', 'steps', 'approval_required', 'auto_approve',
            'input_data', 'output_format', 'templates', 'assigned_to_email',
            'due_date', 'completed_at', 'created_by_email', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'completed_at']


class ComplianceDocumentSerializer(serializers.ModelSerializer):
    """Serializer for compliance documents"""
    document_type_display = serializers.CharField(source='get_document_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    workflow_name = serializers.CharField(source='workflow.name', read_only=True)
    created_by_email = serializers.CharField(source='created_by.email', read_only=True)
    approved_by_email = serializers.CharField(source='approved_by.email', read_only=True)
    file_size_display = serializers.SerializerMethodField()
    
    class Meta:
        model = ComplianceDocument
        fields = [
            'id', 'name', 'document_type', 'document_type_display',
            'status', 'status_display', 'description', 'file_path',
            'file_size', 'file_size_display', 'mime_type', 'content',
            'metadata', 'workflow', 'workflow_name', 'version',
            'is_latest', 'parent_document', 'approved_by_email',
            'approved_at', 'approval_notes', 'submitted_at',
            'submission_reference', 'created_by_email', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'approved_at', 'submitted_at']
    
    def get_file_size_display(self, obj):
        """Get human-readable file size"""
        if not obj.file_size:
            return None
        
        size = obj.file_size
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"


class ComplianceFrameworkSerializer(serializers.ModelSerializer):
    """Serializer for compliance frameworks"""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    created_by_email = serializers.CharField(source='created_by.email', read_only=True)
    
    class Meta:
        model = ComplianceFramework
        fields = [
            'id', 'name', 'code', 'description', 'version', 'status',
            'status_display', 'jurisdiction', 'effective_date',
            'expiry_date', 'requirements', 'created_by_email',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ComplianceAuditLogSerializer(serializers.ModelSerializer):
    """Serializer for compliance audit logs"""
    action_display = serializers.CharField(source='get_action_display', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    
    class Meta:
        model = ComplianceAuditLog
        fields = [
            'id', 'action', 'action_display', 'resource_type',
            'resource_id', 'description', 'old_values', 'new_values',
            'ip_address', 'user_agent', 'user_email', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class TaxReportGenerationSerializer(serializers.Serializer):
    """Serializer for tax report generation request"""
    report_type = serializers.ChoiceField(choices=[
        ('vat_return', 'VAT Return'),
        ('gst_return', 'GST Return'),
        ('income_tax', 'Income Tax Return'),
        ('payroll_tax', 'Payroll Tax Return'),
        ('corporate_tax', 'Corporate Tax Return'),
        ('sales_tax', 'Sales Tax Return'),
    ])
    jurisdiction_id = serializers.IntegerField()
    reporting_period_start = serializers.DateField()
    reporting_period_end = serializers.DateField()
    due_date = serializers.DateField()
    include_calculations = serializers.BooleanField(default=True)
    format = serializers.ChoiceField(choices=['pdf', 'excel', 'json'], default='pdf')


class ComplianceCheckRequestSerializer(serializers.Serializer):
    """Serializer for compliance check request"""
    check_type = serializers.ChoiceField(choices=[
        ('vat', 'VAT'),
        ('gst', 'GST'),
        ('income_tax', 'Income Tax'),
        ('payroll', 'Payroll'),
        ('general', 'General'),
    ])
    jurisdiction_id = serializers.IntegerField()
    reporting_period_start = serializers.DateField()
    reporting_period_end = serializers.DateField()
    data_source = serializers.CharField(default='transactions')
    include_recommendations = serializers.BooleanField(default=True)


class TaxRuleCreationSerializer(serializers.Serializer):
    """Serializer for tax rule creation"""
    name = serializers.CharField(max_length=200)
    description = serializers.CharField(required=False, allow_blank=True)
    rule_type = serializers.ChoiceField(choices=[
        ('rate', 'Tax Rate'),
        ('threshold', 'Threshold'),
        ('exemption', 'Exemption'),
        ('deduction', 'Deduction'),
        ('calculation', 'Calculation Rule'),
        ('validation', 'Validation Rule'),
    ])
    tax_type = serializers.ChoiceField(choices=[
        ('income', 'Income Tax'),
        ('vat', 'VAT'),
        ('gst', 'GST'),
        ('sales', 'Sales Tax'),
        ('payroll', 'Payroll Tax'),
        ('property', 'Property Tax'),
        ('corporate', 'Corporate Tax'),
    ])
    jurisdiction_id = serializers.IntegerField()
    conditions = serializers.JSONField(default=dict)
    calculation_logic = serializers.JSONField(default=dict)
    parameters = serializers.JSONField(default=dict)
    priority = serializers.IntegerField(default=100)
    effective_date = serializers.DateField()


# Enhanced Compliance Serializers

class TaxRuleEngineSerializer(serializers.ModelSerializer):
    """Serializer for tax rule engines"""
    engine_type_display = serializers.CharField(source='get_engine_type_display', read_only=True)
    jurisdiction_name = serializers.CharField(source='jurisdiction.name', read_only=True)
    created_by_email = serializers.CharField(source='created_by.email', read_only=True)
    supported_tax_types_count = serializers.SerializerMethodField()
    
    class Meta:
        model = TaxRuleEngine
        fields = [
            'id', 'name', 'description', 'engine_type', 'engine_type_display',
            'jurisdiction', 'jurisdiction_name', 'tax_types', 'rule_set',
            'thresholds', 'filing_deadlines', 'version', 'is_active',
            'supported_tax_types_count', 'created_by_email', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_supported_tax_types_count(self, obj):
        """Get count of supported tax types"""
        return len(obj.tax_types) if obj.tax_types else 0


class TaxCodeSerializer(serializers.ModelSerializer):
    """Serializer for tax codes"""
    code_type_display = serializers.CharField(source='get_code_type_display', read_only=True)
    jurisdiction_name = serializers.CharField(source='jurisdiction.name', read_only=True)
    created_by_email = serializers.CharField(source='created_by.email', read_only=True)
    rate_display = serializers.SerializerMethodField()
    
    class Meta:
        model = TaxCode
        fields = [
            'id', 'code', 'name', 'description', 'code_type', 'code_type_display',
            'jurisdiction', 'jurisdiction_name', 'applicable_tax_types',
            'rate', 'rate_display', 'conditions', 'is_active', 'effective_date',
            'expiry_date', 'created_by_email', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_rate_display(self, obj):
        """Get formatted rate display"""
        if obj.rate is not None:
            return f"{obj.rate * 100:.2f}%"
        return None


class PreFilingCheckSerializer(serializers.ModelSerializer):
    """Serializer for pre-filing checks"""
    check_type_display = serializers.CharField(source='get_check_type_display', read_only=True)
    severity_display = serializers.CharField(source='get_severity_display', read_only=True)
    rule_engine_name = serializers.CharField(source='rule_engine.name', read_only=True)
    created_by_email = serializers.CharField(source='created_by.email', read_only=True)
    last_run_display = serializers.SerializerMethodField()
    results_count = serializers.SerializerMethodField()
    
    class Meta:
        model = PreFilingCheck
        fields = [
            'id', 'name', 'description', 'check_type', 'check_type_display',
            'severity', 'severity_display', 'rule_engine', 'rule_engine_name',
            'check_rules', 'threshold_config', 'is_automatic', 'schedule_cron',
            'last_run', 'last_run_display', 'is_active', 'priority',
            'results_count', 'created_by_email', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'last_run']
    
    def get_last_run_display(self, obj):
        """Get formatted last run display"""
        if obj.last_run:
            return obj.last_run.strftime('%Y-%m-%d %H:%M')
        return 'Never'
    
    def get_results_count(self, obj):
        """Get count of check results"""
        return obj.results.count()


class PreFilingCheckResultSerializer(serializers.ModelSerializer):
    """Serializer for pre-filing check results"""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    check_name = serializers.CharField(source='pre_filing_check.name', read_only=True)
    check_type = serializers.CharField(source='pre_filing_check.check_type', read_only=True)
    created_by_email = serializers.CharField(source='created_by.email', read_only=True)
    execution_time_display = serializers.SerializerMethodField()
    issues_count = serializers.SerializerMethodField()
    warnings_count = serializers.SerializerMethodField()
    recommendations_count = serializers.SerializerMethodField()
    
    class Meta:
        model = PreFilingCheckResult
        fields = [
            'id', 'pre_filing_check', 'check_name', 'check_type', 'status', 'status_display',
            'started_at', 'completed_at', 'execution_time', 'execution_time_display',
            'issues_found', 'warnings', 'recommendations', 'tax_period_start',
            'tax_period_end', 'entity_data', 'created_by_email',
            'issues_count', 'warnings_count', 'recommendations_count'
        ]
        read_only_fields = ['id', 'started_at']
    
    def get_execution_time_display(self, obj):
        """Get formatted execution time display"""
        if obj.execution_time:
            return f"{obj.execution_time:.2f}s"
        return None
    
    def get_issues_count(self, obj):
        """Get count of issues found"""
        return len(obj.issues_found) if obj.issues_found else 0
    
    def get_warnings_count(self, obj):
        """Get count of warnings"""
        return len(obj.warnings) if obj.warnings else 0
    
    def get_recommendations_count(self, obj):
        """Get count of recommendations"""
        return len(obj.recommendations) if obj.recommendations else 0


class AIComplianceReportSerializer(serializers.ModelSerializer):
    """Serializer for AI compliance reports"""
    report_type_display = serializers.CharField(source='get_report_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    jurisdiction_name = serializers.CharField(source='jurisdiction.name', read_only=True)
    generated_by_email = serializers.CharField(source='generated_by.email', read_only=True)
    confidence_score_display = serializers.SerializerMethodField()
    findings_count = serializers.SerializerMethodField()
    recommendations_count = serializers.SerializerMethodField()
    file_size_display = serializers.SerializerMethodField()
    
    class Meta:
        model = AIComplianceReport
        fields = [
            'id', 'name', 'report_type', 'report_type_display', 'status',
            'status_display', 'jurisdiction', 'jurisdiction_name',
            'tax_period_start', 'tax_period_end', 'ai_model_used',
            'confidence_score', 'confidence_score_display', 'analysis_data',
            'summary', 'detailed_findings', 'recommendations', 'risk_scores',
            'report_file_path', 'report_format', 'generated_by_email',
            'findings_count', 'recommendations_count', 'file_size_display',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_confidence_score_display(self, obj):
        """Get formatted confidence score display"""
        if obj.confidence_score is not None:
            return f"{obj.confidence_score * 100:.1f}%"
        return None
    
    def get_findings_count(self, obj):
        """Get count of detailed findings"""
        return len(obj.detailed_findings) if obj.detailed_findings else 0
    
    def get_recommendations_count(self, obj):
        """Get count of recommendations"""
        return len(obj.recommendations) if obj.recommendations else 0
    
    def get_file_size_display(self, obj):
        """Get human-readable file size"""
        if not obj.report_file_path:
            return None
        
        # In a real implementation, you would get the actual file size
        # For now, return a placeholder
        return "Generated"


class ComplianceRiskScoreSerializer(serializers.ModelSerializer):
    """Serializer for compliance risk scores"""
    risk_category_display = serializers.CharField(source='get_risk_category_display', read_only=True)
    risk_level_display = serializers.CharField(source='get_risk_level_display', read_only=True)
    assessed_by_email = serializers.CharField(source='assessed_by.email', read_only=True)
    risk_factors_count = serializers.SerializerMethodField()
    mitigation_actions_count = serializers.SerializerMethodField()
    
    class Meta:
        model = ComplianceRiskScore
        fields = [
            'id', 'entity_id', 'risk_category', 'risk_category_display',
            'risk_score', 'risk_level', 'risk_level_display', 'risk_factors',
            'mitigation_actions', 'assessment_period_start', 'assessment_period_end',
            'assessed_by_email', 'risk_factors_count', 'mitigation_actions_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_risk_factors_count(self, obj):
        """Get count of risk factors"""
        return len(obj.risk_factors) if obj.risk_factors else 0
    
    def get_mitigation_actions_count(self, obj):
        """Get count of mitigation actions"""
        return len(obj.mitigation_actions) if obj.mitigation_actions else 0


class FilingChecklistSerializer(serializers.ModelSerializer):
    """Serializer for filing checklists"""
    checklist_type_display = serializers.CharField(source='get_checklist_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    jurisdiction_name = serializers.CharField(source='jurisdiction.name', read_only=True)
    created_by_email = serializers.CharField(source='created_by.email', read_only=True)
    reviewed_by_email = serializers.CharField(source='reviewed_by.email', read_only=True)
    completion_percentage_display = serializers.SerializerMethodField()
    items_count = serializers.SerializerMethodField()
    completed_items_count = serializers.SerializerMethodField()
    days_until_due = serializers.SerializerMethodField()
    
    class Meta:
        model = FilingChecklist
        fields = [
            'id', 'name', 'checklist_type', 'checklist_type_display', 'status',
            'status_display', 'jurisdiction', 'jurisdiction_name',
            'filing_period_start', 'filing_period_end', 'due_date', 'days_until_due',
            'checklist_items', 'completion_percentage', 'completion_percentage_display',
            'overall_risk_score', 'risk_factors', 'created_by_email', 'reviewed_by_email',
            'items_count', 'completed_items_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_completion_percentage_display(self, obj):
        """Get formatted completion percentage display"""
        return f"{obj.completion_percentage:.1f}%"
    
    def get_items_count(self, obj):
        """Get total count of checklist items"""
        return len(obj.checklist_items) if obj.checklist_items else 0
    
    def get_completed_items_count(self, obj):
        """Get count of completed items"""
        if not obj.checklist_items:
            return 0
        return len([item for item in obj.checklist_items if item.get('status') == 'completed'])
    
    def get_days_until_due(self, obj):
        """Get days until due date"""
        if obj.due_date:
            delta = obj.due_date - timezone.now().date()
            return delta.days
        return None


# Request Serializers for API Operations

class TaxCalculationRequestSerializer(serializers.Serializer):
    """Serializer for tax calculation requests"""
    tax_type = serializers.ChoiceField(choices=[
        ('income', 'Income Tax'),
        ('vat', 'VAT'),
        ('gst', 'GST'),
        ('sales', 'Sales Tax'),
        ('payroll', 'Payroll Tax'),
        ('property', 'Property Tax'),
        ('corporate', 'Corporate Tax'),
    ])
    base_amount = serializers.DecimalField(max_digits=15, decimal_places=2)
    context = serializers.JSONField(default=dict, required=False)


class PreFilingCheckRequestSerializer(serializers.Serializer):
    """Serializer for pre-filing check requests"""
    check_types = serializers.ListField(
        child=serializers.ChoiceField(choices=[
            ('missing_invoices', 'Missing Invoices'),
            ('tax_code_validation', 'Tax Code Validation'),
            ('amount_validation', 'Amount Validation'),
            ('threshold_check', 'Threshold Check'),
            ('deadline_check', 'Deadline Check'),
            ('consistency_check', 'Consistency Check'),
            ('completeness_check', 'Completeness Check'),
        ]),
        required=False
    )
    tax_period_start = serializers.DateField()
    tax_period_end = serializers.DateField()
    entity_data = serializers.JSONField()


class AIReportGenerationRequestSerializer(serializers.Serializer):
    """Serializer for AI report generation requests"""
    report_type = serializers.ChoiceField(choices=[
        ('vat_summary', 'VAT Summary'),
        ('gst_summary', 'GST Summary'),
        ('income_tax_estimation', 'Income Tax Estimation'),
        ('filing_checklist', 'Filing Checklist'),
        ('risk_assessment', 'Risk Assessment'),
        ('compliance_scorecard', 'Compliance Scorecard'),
    ])
    tax_period_start = serializers.DateField()
    tax_period_end = serializers.DateField()
    entity_data = serializers.JSONField()
    format = serializers.ChoiceField(choices=['pdf', 'excel', 'json'], default='pdf')


class FilingChecklistRequestSerializer(serializers.Serializer):
    """Serializer for filing checklist requests"""
    filing_type = serializers.ChoiceField(choices=[
        ('vat_filing', 'VAT Filing'),
        ('gst_filing', 'GST Filing'),
        ('income_tax_filing', 'Income Tax Filing'),
        ('corporate_tax_filing', 'Corporate Tax Filing'),
        ('payroll_tax_filing', 'Payroll Tax Filing'),
    ])
    tax_period_start = serializers.DateField()
    tax_period_end = serializers.DateField()
    entity_data = serializers.JSONField()


class ChecklistItemUpdateSerializer(serializers.Serializer):
    """Serializer for updating checklist items"""
    item_id = serializers.CharField()
    status = serializers.ChoiceField(choices=[
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('skipped', 'Skipped'),
    ])
    notes = serializers.CharField(required=False, allow_blank=True)


class RiskAssessmentRequestSerializer(serializers.Serializer):
    """Serializer for risk assessment requests"""
    entity_id = serializers.CharField()
    assessment_period_start = serializers.DateField()
    assessment_period_end = serializers.DateField()
    risk_categories = serializers.ListField(
        child=serializers.ChoiceField(choices=[
            ('tax_liability', 'Tax Liability Risk'),
            ('filing_compliance', 'Filing Compliance Risk'),
            ('audit_risk', 'Audit Risk'),
            ('penalty_risk', 'Penalty Risk'),
            ('interest_risk', 'Interest Risk'),
            ('documentation_risk', 'Documentation Risk'),
            ('calculation_risk', 'Calculation Risk'),
        ]),
        required=False
    )
    include_mitigation = serializers.BooleanField(default=True)