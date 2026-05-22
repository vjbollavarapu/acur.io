from django.urls import path
from . import views, tax_views

urlpatterns = [
    # Enhanced Tax Rule Engine
    path('tax/jurisdictions/', views.TaxJurisdictionListView.as_view(), name='tax-jurisdiction-list'),
    path('tax/jurisdictions/<int:pk>/', views.TaxJurisdictionDetailView.as_view(), name='tax-jurisdiction-detail'),
    
    path('tax/rules/', views.TaxRuleListView.as_view(), name='tax-rule-list'),
    path('tax/rules/<int:pk>/', views.TaxRuleDetailView.as_view(), name='tax-rule-detail'),
    
    path('tax/rule-engines/', views.TaxRuleEngineListView.as_view(), name='tax-rule-engine-list'),
    path('tax/rule-engines/<int:pk>/', views.TaxRuleEngineDetailView.as_view(), name='tax-rule-engine-detail'),
    
    path('tax/codes/', views.TaxCodeListView.as_view(), name='tax-code-list'),
    path('tax/codes/<int:pk>/', views.TaxCodeDetailView.as_view(), name='tax-code-detail'),
    
    # Tax Calculation
    path('tax/calculate/', views.calculate_tax, name='calculate-tax'),
    
    # Pre-filing Checks
    path('pre-filing-checks/', views.PreFilingCheckListView.as_view(), name='pre-filing-check-list'),
    path('pre-filing-checks/<uuid:pk>/', views.PreFilingCheckDetailView.as_view(), name='pre-filing-check-detail'),
    path('pre-filing-checks/run/', views.run_pre_filing_checks, name='run-pre-filing-checks'),
    
    # AI Compliance Reports
    path('ai-reports/', views.AIComplianceReportListView.as_view(), name='ai-compliance-report-list'),
    path('ai-reports/<uuid:pk>/', views.AIComplianceReportDetailView.as_view(), name='ai-compliance-report-detail'),
    path('ai-reports/generate/', views.generate_ai_report, name='generate-ai-report'),
    
    # Filing Checklists
    path('filing-checklists/', views.FilingChecklistListView.as_view(), name='filing-checklist-list'),
    path('filing-checklists/<uuid:pk>/', views.FilingChecklistDetailView.as_view(), name='filing-checklist-detail'),
    path('filing-checklists/create/', views.create_filing_checklist, name='create-filing-checklist'),
    path('filing-checklists/<uuid:checklist_id>/update-item/', views.update_checklist_item, name='update-checklist-item'),
    
    # Risk Assessment
    path('risk-scores/', views.ComplianceRiskScoreListView.as_view(), name='compliance-risk-score-list'),
    path('risk-assessment/', views.assess_compliance_risk, name='assess-compliance-risk'),
    
    # Legacy Tax Views (for backward compatibility)
    path('tax/jurisdictions/legacy/', tax_views.list_tax_jurisdictions, name='list-tax-jurisdictions-legacy'),
    path('tax/rules/legacy/', tax_views.list_tax_rules, name='list-tax-rules-legacy'),
    path('tax/rules/create/legacy/', tax_views.create_tax_rule, name='create-tax-rule-legacy'),
    
    # Legacy AI compliance checks
    path('ai/check/', tax_views.run_ai_compliance_check, name='run-ai-compliance-check'),
    path('ai/check/<uuid:check_id>/results/', tax_views.get_compliance_check_results, name='get-compliance-check-results'),
    
    # Legacy Tax report generation
    path('tax/reports/generate/', tax_views.generate_tax_report_endpoint, name='generate-tax-report'),
    path('tax/reports/<uuid:report_id>/status/', tax_views.get_tax_report_status, name='get-tax-report-status'),
    path('tax/reports/', tax_views.list_tax_reports, name='list-tax-reports'),
    
    # Legacy compliance frameworks
    path('frameworks/', views.ComplianceFrameworkListView.as_view(), name='compliance-framework-list'),
    path('frameworks/<uuid:pk>/', views.ComplianceFrameworkDetailView.as_view(), name='compliance-framework-detail'),
    
    # Legacy compliance workflows
    path('workflows/', views.ComplianceWorkflowListView.as_view(), name='compliance-workflow-list'),
    path('workflows/<uuid:pk>/', views.ComplianceWorkflowDetailView.as_view(), name='compliance-workflow-detail'),
    path('workflows/<uuid:workflow_id>/documents/', views.ComplianceDocumentListView.as_view(), name='compliance-document-list'),
    path('workflows/<uuid:workflow_id>/checks/', views.ComplianceCheckListView.as_view(), name='compliance-check-list'),
    
    # Legacy compliance documents
    path('documents/', views.ComplianceDocumentListView.as_view(), name='compliance-document-list'),
    path('documents/<uuid:pk>/', views.ComplianceDocumentDetailView.as_view(), name='compliance-document-detail'),
    
    # Legacy compliance checks
    path('checks/', views.ComplianceCheckListView.as_view(), name='compliance-check-list'),
    path('checks/<uuid:pk>/', views.ComplianceCheckDetailView.as_view(), name='compliance-check-detail'),
    
    # Audit logs
    path('audit-logs/', views.ComplianceAuditLogListView.as_view(), name='compliance-audit-log-list'),
    
    # Statistics
    path('stats/', views.compliance_stats, name='compliance-stats'),
    path('dashboard-stats/', views.compliance_dashboard_stats, name='compliance-dashboard-stats'),
]
