from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db import models
from datetime import datetime, timedelta
import logging

from .models import (
    ComplianceFramework, ComplianceWorkflow, ComplianceDocument,
    ComplianceCheck, ComplianceAuditLog, TaxJurisdiction, TaxRule,
    TaxReport, TaxCalculation, TaxRuleEngine, PreFilingCheck,
    PreFilingCheckResult, TaxCode, AIComplianceReport,
    ComplianceRiskScore, FilingChecklist
)
from .serializers import (
    ComplianceFrameworkSerializer, ComplianceWorkflowSerializer,
    ComplianceDocumentSerializer, ComplianceCheckSerializer,
    ComplianceAuditLogSerializer, TaxJurisdictionSerializer,
    TaxRuleSerializer, TaxReportSerializer, TaxCalculationSerializer,
    TaxRuleEngineSerializer, PreFilingCheckSerializer,
    PreFilingCheckResultSerializer, TaxCodeSerializer,
    AIComplianceReportSerializer, ComplianceRiskScoreSerializer,
    FilingChecklistSerializer, TaxCalculationRequestSerializer,
    PreFilingCheckRequestSerializer, AIReportGenerationRequestSerializer,
    FilingChecklistRequestSerializer, ChecklistItemUpdateSerializer,
    RiskAssessmentRequestSerializer
)
from .tax_rule_engine import TaxRuleEngine as TaxEngine
from .ai_report_generator import AIReportGenerator

logger = logging.getLogger(__name__)


class ComplianceFrameworkListView(generics.ListCreateAPIView):
    """
    List and create compliance frameworks
    """
    queryset = ComplianceFramework.objects.all()
    serializer_class = ComplianceFrameworkSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class ComplianceFrameworkDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a compliance framework
    """
    queryset = ComplianceFramework.objects.all()
    serializer_class = ComplianceFrameworkSerializer
    permission_classes = [permissions.IsAuthenticated]


class ComplianceWorkflowListView(generics.ListCreateAPIView):
    """
    List and create compliance workflows
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        return ComplianceWorkflowSerializer
    
    def get_queryset(self):
        return ComplianceWorkflow.objects.filter(created_by=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class ComplianceWorkflowDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a compliance workflow
    """
    serializer_class = ComplianceWorkflowSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return ComplianceWorkflow.objects.filter(created_by=self.request.user)


class ComplianceDocumentListView(generics.ListCreateAPIView):
    """
    List and create compliance documents
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        return ComplianceDocumentSerializer
    
    def get_queryset(self):
        return ComplianceDocument.objects.filter(created_by=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class ComplianceDocumentDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a compliance document
    """
    serializer_class = ComplianceDocumentSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return ComplianceDocument.objects.filter(created_by=self.request.user)


class ComplianceCheckListView(generics.ListCreateAPIView):
    """
    List and create compliance checks
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        return ComplianceCheckSerializer
    
    def get_queryset(self):
        return ComplianceCheck.objects.filter(created_by=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class ComplianceCheckDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a compliance check
    """
    serializer_class = ComplianceCheckSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return ComplianceCheck.objects.filter(created_by=self.request.user)


class ComplianceAuditLogListView(generics.ListAPIView):
    """
    List compliance audit logs
    """
    queryset = ComplianceAuditLog.objects.all()
    serializer_class = ComplianceAuditLogSerializer
    permission_classes = [permissions.IsAuthenticated]


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def compliance_stats(request):
    """
    Get compliance statistics
    """
    user = request.user
    
    # Calculate stats
    total_workflows = ComplianceWorkflow.objects.filter(created_by=user).count()
    active_workflows = ComplianceWorkflow.objects.filter(created_by=user, status='active').count()
    completed_workflows = ComplianceWorkflow.objects.filter(created_by=user, status='completed').count()
    overdue_workflows = 0  # Calculate based on due_date
    
    total_documents = ComplianceDocument.objects.filter(created_by=user).count()
    pending_approvals = ComplianceDocument.objects.filter(created_by=user, status='review').count()
    
    total_checks = ComplianceCheck.objects.filter(created_by=user).count()
    failed_checks = ComplianceCheck.objects.filter(created_by=user, status='failed').count()
    
    compliance_rate = 0.0  # Calculate based on completed vs total
    
    stats = {
        'total_workflows': total_workflows,
        'active_workflows': active_workflows,
        'completed_workflows': completed_workflows,
        'overdue_workflows': overdue_workflows,
        'total_documents': total_documents,
        'pending_approvals': pending_approvals,
        'total_checks': total_checks,
        'failed_checks': failed_checks,
        'compliance_rate': compliance_rate,
    }
    
    return Response(stats)


# Enhanced Compliance Views

class TaxJurisdictionListView(generics.ListCreateAPIView):
    """List and create tax jurisdictions"""
    queryset = TaxJurisdiction.objects.all()
    serializer_class = TaxJurisdictionSerializer
    permission_classes = [permissions.IsAuthenticated]


class TaxJurisdictionDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete a tax jurisdiction"""
    queryset = TaxJurisdiction.objects.all()
    serializer_class = TaxJurisdictionSerializer
    permission_classes = [permissions.IsAuthenticated]


class TaxRuleListView(generics.ListCreateAPIView):
    """List and create tax rules"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        return TaxRuleSerializer
    
    def get_queryset(self):
        return TaxRule.objects.filter(tenant=self.request.tenant)
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user, tenant=self.request.tenant)


class TaxRuleDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete a tax rule"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        return TaxRuleSerializer
    
    def get_queryset(self):
        return TaxRule.objects.filter(tenant=self.request.tenant)


class TaxRuleEngineListView(generics.ListCreateAPIView):
    """List and create tax rule engines"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        return TaxRuleEngineSerializer
    
    def get_queryset(self):
        return TaxRuleEngine.objects.filter(tenant=self.request.tenant)
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user, tenant=self.request.tenant)


class TaxRuleEngineDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete a tax rule engine"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        return TaxRuleEngineSerializer
    
    def get_queryset(self):
        return TaxRuleEngine.objects.filter(tenant=self.request.tenant)


class TaxCodeListView(generics.ListCreateAPIView):
    """List and create tax codes"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        return TaxCodeSerializer
    
    def get_queryset(self):
        return TaxCode.objects.filter(tenant=self.request.tenant)
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user, tenant=self.request.tenant)


class TaxCodeDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete a tax code"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        return TaxCodeSerializer
    
    def get_queryset(self):
        return TaxCode.objects.filter(tenant=self.request.tenant)


class PreFilingCheckListView(generics.ListCreateAPIView):
    """List and create pre-filing checks"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        return PreFilingCheckSerializer
    
    def get_queryset(self):
        return PreFilingCheck.objects.filter(tenant=self.request.tenant)
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user, tenant=self.request.tenant)


class PreFilingCheckDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete a pre-filing check"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        return PreFilingCheckSerializer
    
    def get_queryset(self):
        return PreFilingCheck.objects.filter(tenant=self.request.tenant)


class AIComplianceReportListView(generics.ListCreateAPIView):
    """List and create AI compliance reports"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        return AIComplianceReportSerializer
    
    def get_queryset(self):
        return AIComplianceReport.objects.filter(tenant=self.request.tenant)
    
    def perform_create(self, serializer):
        serializer.save(generated_by=self.request.user, tenant=self.request.tenant)


class AIComplianceReportDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete an AI compliance report"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        return AIComplianceReportSerializer
    
    def get_queryset(self):
        return AIComplianceReport.objects.filter(tenant=self.request.tenant)


class FilingChecklistListView(generics.ListCreateAPIView):
    """List and create filing checklists"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        return FilingChecklistSerializer
    
    def get_queryset(self):
        return FilingChecklist.objects.filter(tenant=self.request.tenant)
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user, tenant=self.request.tenant)


class FilingChecklistDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete a filing checklist"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        return FilingChecklistSerializer
    
    def get_queryset(self):
        return FilingChecklist.objects.filter(tenant=self.request.tenant)


class ComplianceRiskScoreListView(generics.ListCreateAPIView):
    """List and create compliance risk scores"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        return ComplianceRiskScoreSerializer
    
    def get_queryset(self):
        return ComplianceRiskScore.objects.filter(tenant=self.request.tenant)
    
    def perform_create(self, serializer):
        serializer.save(assessed_by=self.request.user, tenant=self.request.tenant)


# API Views for Enhanced Compliance Operations

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def calculate_tax(request):
    """
    Calculate tax using the tax rule engine
    """
    serializer = TaxCalculationRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Get jurisdiction from request or default
        jurisdiction_code = request.data.get('jurisdiction_code', 'US')
        
        # Initialize tax engine
        tax_engine = TaxEngine(
            tenant_id=str(request.tenant.id),
            jurisdiction_code=jurisdiction_code
        )
        
        # Calculate tax
        result = tax_engine.calculate_tax(
            tax_type=serializer.validated_data['tax_type'],
            base_amount=serializer.validated_data['base_amount'],
            context=serializer.validated_data.get('context', {})
        )
        
        return Response({
            'base_amount': float(result.base_amount),
            'tax_amount': float(result.tax_amount),
            'effective_rate': float(result.effective_rate),
            'applied_rules': result.applied_rules,
            'breakdown': result.breakdown,
            'confidence_score': result.confidence_score
        })
        
    except Exception as e:
        logger.error(f"Tax calculation error: {str(e)}")
        return Response(
            {'error': 'Tax calculation failed', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def run_pre_filing_checks(request):
    """
    Run pre-filing compliance checks
    """
    serializer = PreFilingCheckRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Get jurisdiction from request or default
        jurisdiction_code = request.data.get('jurisdiction_code', 'US')
        
        # Initialize tax engine
        tax_engine = TaxEngine(
            tenant_id=str(request.tenant.id),
            jurisdiction_code=jurisdiction_code
        )
        
        # Run pre-filing checks
        results = tax_engine.run_pre_filing_checks(
            tax_period_start=serializer.validated_data['tax_period_start'],
            tax_period_end=serializer.validated_data['tax_period_end'],
            entity_data=serializer.validated_data['entity_data']
        )
        
        # Generate risk score
        risk_score = tax_engine.generate_risk_score(
            entity_data=serializer.validated_data['entity_data'],
            check_results=results
        )
        
        # Serialize results
        serialized_results = []
        for result in results:
            serialized_results.append({
                'check_type': result.check_type,
                'status': result.status,
                'issues_found': result.issues_found,
                'recommendations': result.recommendations,
                'risk_score': result.risk_score,
                'severity': result.severity.value
            })
        
        return Response({
            'check_results': serialized_results,
            'overall_risk_score': {
                'risk_score': risk_score.risk_score,
                'risk_level': risk_score.risk_level,
                'risk_factors': risk_score.risk_factors,
                'mitigation_actions': risk_score.mitigation_actions
            }
        })
        
    except Exception as e:
        logger.error(f"Pre-filing check error: {str(e)}")
        return Response(
            {'error': 'Pre-filing check failed', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def generate_ai_report(request):
    """
    Generate AI-powered compliance report
    """
    serializer = AIReportGenerationRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Get jurisdiction from request or default
        jurisdiction_code = request.data.get('jurisdiction_code', 'US')
        
        # Initialize AI report generator
        report_generator = AIReportGenerator(
            tenant_id=str(request.tenant.id),
            jurisdiction_code=jurisdiction_code
        )
        
        report_type = serializer.validated_data['report_type']
        tax_period_start = serializer.validated_data['tax_period_start']
        tax_period_end = serializer.validated_data['tax_period_end']
        entity_data = serializer.validated_data['entity_data']
        
        # Generate report based on type
        if report_type == 'vat_summary':
            report = report_generator.generate_vat_summary_report(
                tax_period_start=tax_period_start,
                tax_period_end=tax_period_end,
                entity_data=entity_data
            )
        elif report_type == 'gst_summary':
            report = report_generator.generate_gst_summary_report(
                tax_period_start=tax_period_start,
                tax_period_end=tax_period_end,
                entity_data=entity_data
            )
        elif report_type == 'income_tax_estimation':
            tax_year = tax_period_start.year
            report = report_generator.generate_income_tax_estimation(
                tax_year=tax_year,
                entity_data=entity_data
            )
        elif report_type == 'filing_checklist':
            filing_type = request.data.get('filing_type', 'vat')
            ai_report, checklist = report_generator.generate_filing_checklist(
                filing_type=filing_type,
                tax_period_start=tax_period_start,
                tax_period_end=tax_period_end,
                entity_data=entity_data
            )
            
            return Response({
                'ai_report': AIComplianceReportSerializer(ai_report).data,
                'filing_checklist': FilingChecklistSerializer(checklist).data
            })
        else:
            return Response(
                {'error': 'Unsupported report type'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Export to requested format
        export_format = serializer.validated_data.get('format', 'pdf')
        if export_format == 'pdf':
            response = report_generator.export_report_to_pdf(report)
            return response
        elif export_format == 'excel':
            response = report_generator.export_report_to_excel(report)
            return response
        else:
            # Return JSON response
            return Response(AIComplianceReportSerializer(report).data)
        
    except Exception as e:
        logger.error(f"AI report generation error: {str(e)}")
        return Response(
            {'error': 'AI report generation failed', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_filing_checklist(request):
    """
    Create filing checklist with AI-generated risk scores
    """
    serializer = FilingChecklistRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Get jurisdiction from request or default
        jurisdiction_code = request.data.get('jurisdiction_code', 'US')
        
        # Initialize AI report generator
        report_generator = AIReportGenerator(
            tenant_id=str(request.tenant.id),
            jurisdiction_code=jurisdiction_code
        )
        
        # Generate filing checklist
        ai_report, checklist = report_generator.generate_filing_checklist(
            filing_type=serializer.validated_data['filing_type'],
            tax_period_start=serializer.validated_data['tax_period_start'],
            tax_period_end=serializer.validated_data['tax_period_end'],
            entity_data=serializer.validated_data['entity_data']
        )
        
        return Response({
            'ai_report': AIComplianceReportSerializer(ai_report).data,
            'filing_checklist': FilingChecklistSerializer(checklist).data
        })
        
    except Exception as e:
        logger.error(f"Filing checklist creation error: {str(e)}")
        return Response(
            {'error': 'Filing checklist creation failed', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['PUT'])
@permission_classes([permissions.IsAuthenticated])
def update_checklist_item(request, checklist_id):
    """
    Update checklist item status
    """
    checklist = get_object_or_404(
        FilingChecklist.objects.filter(tenant=request.tenant),
        id=checklist_id
    )
    
    serializer = ChecklistItemUpdateSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        item_id = serializer.validated_data['item_id']
        new_status = serializer.validated_data['status']
        notes = serializer.validated_data.get('notes', '')
        
        # Update checklist item
        checklist_items = checklist.checklist_items
        for item in checklist_items:
            if item.get('id') == item_id:
                item['status'] = new_status
                if notes:
                    item['notes'] = notes
                break
        
        # Recalculate completion percentage
        completed_items = len([item for item in checklist_items if item.get('status') == 'completed'])
        checklist.completion_percentage = (completed_items / len(checklist_items)) * 100
        
        # Update status based on completion
        if checklist.completion_percentage == 100:
            checklist.status = 'completed'
        elif checklist.completion_percentage > 0:
            checklist.status = 'in_progress'
        
        checklist.save()
        
        return Response(FilingChecklistSerializer(checklist).data)
        
    except Exception as e:
        logger.error(f"Checklist item update error: {str(e)}")
        return Response(
            {'error': 'Checklist item update failed', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def assess_compliance_risk(request):
    """
    Assess compliance risk for entity
    """
    serializer = RiskAssessmentRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        # Get jurisdiction from request or default
        jurisdiction_code = request.data.get('jurisdiction_code', 'US')
        
        # Initialize tax engine
        tax_engine = TaxEngine(
            tenant_id=str(request.tenant.id),
            jurisdiction_code=jurisdiction_code
        )
        
        # Create entity data for risk assessment
        entity_data = {
            'entity_id': serializer.validated_data['entity_id'],
            'period_start': serializer.validated_data['assessment_period_start'],
            'period_end': serializer.validated_data['assessment_period_end'],
            # Add more entity data as needed
        }
        
        # Run pre-filing checks for risk assessment
        check_results = tax_engine.run_pre_filing_checks(
            tax_period_start=serializer.validated_data['assessment_period_start'],
            tax_period_end=serializer.validated_data['assessment_period_end'],
            entity_data=entity_data
        )
        
        # Generate risk score
        risk_score = tax_engine.generate_risk_score(
            entity_data=entity_data,
            check_results=check_results
        )
        
        return Response(ComplianceRiskScoreSerializer(risk_score).data)
        
    except Exception as e:
        logger.error(f"Risk assessment error: {str(e)}")
        return Response(
            {'error': 'Risk assessment failed', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def compliance_dashboard_stats(request):
    """
    Get enhanced compliance dashboard statistics
    """
    try:
        tenant = request.tenant
        
        # Basic stats
        total_workflows = ComplianceWorkflow.objects.filter(tenant=tenant).count()
        active_workflows = ComplianceWorkflow.objects.filter(tenant=tenant, status='active').count()
        completed_workflows = ComplianceWorkflow.objects.filter(tenant=tenant, status='completed').count()
        
        # Enhanced stats
        total_reports = AIComplianceReport.objects.filter(tenant=tenant).count()
        completed_reports = AIComplianceReport.objects.filter(tenant=tenant, status='completed').count()
        
        total_checklists = FilingChecklist.objects.filter(tenant=tenant).count()
        completed_checklists = FilingChecklist.objects.filter(tenant=tenant, status='completed').count()
        
        total_risk_scores = ComplianceRiskScore.objects.filter(tenant=tenant).count()
        high_risk_entities = ComplianceRiskScore.objects.filter(
            tenant=tenant, risk_level='high'
        ).count()
        critical_risk_entities = ComplianceRiskScore.objects.filter(
            tenant=tenant, risk_level='critical'
        ).count()
        
        # Calculate compliance rate
        if total_workflows > 0:
            compliance_rate = (completed_workflows / total_workflows) * 100
        else:
            compliance_rate = 0
        
        # Calculate average risk score
        avg_risk_score = ComplianceRiskScore.objects.filter(tenant=tenant).aggregate(
            avg_risk=models.Avg('risk_score')
        )['avg_risk'] or 0
        
        stats = {
            'workflows': {
                'total': total_workflows,
                'active': active_workflows,
                'completed': completed_workflows,
                'compliance_rate': round(compliance_rate, 2)
            },
            'reports': {
                'total': total_reports,
                'completed': completed_reports,
                'completion_rate': round((completed_reports / max(total_reports, 1)) * 100, 2)
            },
            'checklists': {
                'total': total_checklists,
                'completed': completed_checklists,
                'completion_rate': round((completed_checklists / max(total_checklists, 1)) * 100, 2)
            },
            'risk_assessment': {
                'total_assessments': total_risk_scores,
                'high_risk_entities': high_risk_entities,
                'critical_risk_entities': critical_risk_entities,
                'average_risk_score': round(avg_risk_score, 2)
            }
        }
        
        return Response(stats)
        
    except Exception as e:
        logger.error(f"Dashboard stats error: {str(e)}")
        return Response(
            {'error': 'Failed to fetch dashboard stats', 'details': str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )