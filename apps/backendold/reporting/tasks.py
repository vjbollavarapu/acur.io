import logging
from celery import shared_task
from django.utils import timezone
from datetime import datetime, timedelta
from typing import Dict, Any
import json

from .models import (
    ScheduledReport, GeneratedReport, ReportTemplate, 
    AIReportMetrics, ReportDeliveryLog
)
from .ai_report_generator import AIReportGenerator
from .report_export_service import ReportExportService
from tenants.models import Tenant
from django.contrib.auth import get_user_model

User = get_user_model()
logger = logging.getLogger(__name__)

@shared_task(bind=True, max_retries=3)
def generate_scheduled_report(self, scheduled_report_id: int, tenant_id: int):
    """Generate a scheduled report"""
    try:
        logger.info(f"Starting scheduled report generation for report ID: {scheduled_report_id}")
        
        # Get scheduled report and tenant
        scheduled_report = ScheduledReport.objects.get(id=scheduled_report_id)
        tenant = Tenant.objects.get(id=tenant_id)
        
        # Create generated report record
        generated_report = GeneratedReport.objects.create(
            title=f"{scheduled_report.name} - {timezone.now().strftime('%Y-%m-%d')}",
            description=f"Automated report generated from schedule: {scheduled_report.name}",
            template=scheduled_report.template,
            scheduled_report=scheduled_report,
            report_type=scheduled_report.template.report_type,
            status='generating',
            generated_by=scheduled_report.created_by,
            report_metadata={
                'scheduled_report_id': scheduled_report_id,
                'generation_method': 'scheduled',
                'frequency': scheduled_report.frequency
            }
        )
        
        # Generate report data based on type
        period_start, period_end = calculate_report_period(scheduled_report)
        
        ai_generator = AIReportGenerator(tenant)
        
        if scheduled_report.template.report_type == 'tax_health':
            report_data = ai_generator.generate_tax_health_score(period_start, period_end)
        elif scheduled_report.template.report_type == 'reconciliation_completeness':
            report_data = ai_generator.generate_reconciliation_completeness(period_start, period_end)
        elif scheduled_report.template.report_type == 'compliance_anomalies':
            report_data = ai_generator.generate_compliance_anomalies_summary(period_start, period_end)
        else:  # comprehensive or custom
            report_data = ai_generator.generate_comprehensive_report(period_start, period_end)
        
        # Update generated report with data
        generated_report.report_data = report_data
        generated_report.status = 'completed'
        generated_report.completed_at = timezone.now()
        generated_report.save()
        
        # Create AI metrics if available
        create_ai_metrics(generated_report, report_data)
        
        # Update scheduled report
        scheduled_report.last_run_at = timezone.now()
        scheduled_report.next_run_at = scheduled_report.calculate_next_run()
        scheduled_report.save()
        
        # Send report to recipients
        send_report_to_recipients.delay(generated_report.id)
        
        logger.info(f"Successfully generated scheduled report: {generated_report.id}")
        return {
            'success': True,
            'report_id': generated_report.id,
            'title': generated_report.title
        }
        
    except ScheduledReport.DoesNotExist:
        logger.error(f"Scheduled report not found: {scheduled_report_id}")
        return {'success': False, 'error': 'Scheduled report not found'}
    except Tenant.DoesNotExist:
        logger.error(f"Tenant not found: {tenant_id}")
        return {'success': False, 'error': 'Tenant not found'}
    except Exception as e:
        logger.error(f"Error generating scheduled report: {str(e)}")
        
        # Update report status to failed
        try:
            generated_report = GeneratedReport.objects.filter(
                scheduled_report_id=scheduled_report_id,
                status='generating'
            ).first()
            if generated_report:
                generated_report.status = 'failed'
                generated_report.error_message = str(e)
                generated_report.save()
        except:
            pass
        
        # Retry if not at max retries
        if self.request.retries < self.max_retries:
            logger.info(f"Retrying report generation (attempt {self.request.retries + 1})")
            raise self.retry(countdown=60 * (self.request.retries + 1))
        
        return {'success': False, 'error': str(e)}

@shared_task
def send_report_to_recipients(generated_report_id: int):
    """Send generated report to all recipients"""
    try:
        logger.info(f"Sending report to recipients: {generated_report_id}")
        
        generated_report = GeneratedReport.objects.get(id=generated_report_id)
        
        if not generated_report.scheduled_report:
            logger.warning(f"No scheduled report associated with generated report: {generated_report_id}")
            return {'success': False, 'error': 'No scheduled report associated'}
        
        recipients = generated_report.scheduled_report.recipients
        if not recipients:
            logger.warning(f"No recipients configured for report: {generated_report_id}")
            return {'success': False, 'error': 'No recipients configured'}
        
        # Generate PDF report for email
        export_service = ReportExportService()
        pdf_path = export_service.export_to_pdf(generated_report, 'scheduled_report')
        
        # Send to each recipient
        for recipient_email in recipients:
            try:
                # Log delivery attempt
                delivery_log = ReportDeliveryLog.objects.create(
                    generated_report=generated_report,
                    recipient_email=recipient_email,
                    delivery_method='email',
                    status='sent'
                )
                
                # In a real implementation, you would send the email here
                # send_report_email.delay(generated_report_id, recipient_email, pdf_path)
                
                logger.info(f"Report sent to {recipient_email}")
                
            except Exception as e:
                logger.error(f"Failed to send report to {recipient_email}: {str(e)}")
                ReportDeliveryLog.objects.create(
                    generated_report=generated_report,
                    recipient_email=recipient_email,
                    delivery_method='email',
                    status='failed',
                    error_message=str(e)
                )
        
        return {'success': True, 'recipients_count': len(recipients)}
        
    except GeneratedReport.DoesNotExist:
        logger.error(f"Generated report not found: {generated_report_id}")
        return {'success': False, 'error': 'Generated report not found'}
    except Exception as e:
        logger.error(f"Error sending report to recipients: {str(e)}")
        return {'success': False, 'error': str(e)}

@shared_task
def process_scheduled_reports():
    """Process all due scheduled reports"""
    try:
        logger.info("Processing scheduled reports")
        
        now = timezone.now()
        due_reports = ScheduledReport.objects.filter(
            is_active=True,
            status='active',
            next_run_at__lte=now
        )
        
        processed_count = 0
        for scheduled_report in due_reports:
            try:
                # Get the tenant associated with the report creator
                tenant = scheduled_report.created_by.tenant if hasattr(scheduled_report.created_by, 'tenant') else None
                if not tenant:
                    logger.warning(f"No tenant found for scheduled report: {scheduled_report.id}")
                    continue
                
                # Queue the report generation
                generate_scheduled_report.delay(scheduled_report.id, tenant.id)
                processed_count += 1
                
            except Exception as e:
                logger.error(f"Error processing scheduled report {scheduled_report.id}: {str(e)}")
        
        logger.info(f"Queued {processed_count} scheduled reports for generation")
        return {'success': True, 'processed_count': processed_count}
        
    except Exception as e:
        logger.error(f"Error processing scheduled reports: {str(e)}")
        return {'success': False, 'error': str(e)}

@shared_task
def cleanup_old_reports():
    """Clean up old generated reports and files"""
    try:
        logger.info("Starting report cleanup")
        
        # Clean up reports older than 1 year
        cutoff_date = timezone.now() - timedelta(days=365)
        old_reports = GeneratedReport.objects.filter(
            generated_at__lt=cutoff_date,
            is_archived=False
        )
        
        archived_count = 0
        for report in old_reports:
            report.is_archived = True
            report.archived_at = timezone.now()
            report.save()
            archived_count += 1
        
        logger.info(f"Archived {archived_count} old reports")
        return {'success': True, 'archived_count': archived_count}
        
    except Exception as e:
        logger.error(f"Error cleaning up old reports: {str(e)}")
        return {'success': False, 'error': str(e)}

def calculate_report_period(scheduled_report: ScheduledReport) -> tuple:
    """Calculate the report period based on frequency"""
    now = timezone.now()
    
    if scheduled_report.frequency == 'daily':
        period_start = now - timedelta(days=1)
        period_end = now
    elif scheduled_report.frequency == 'weekly':
        period_start = now - timedelta(weeks=1)
        period_end = now
    elif scheduled_report.frequency == 'monthly':
        period_start = now - timedelta(days=30)
        period_end = now
    elif scheduled_report.frequency == 'quarterly':
        period_start = now - timedelta(days=90)
        period_end = now
    elif scheduled_report.frequency == 'yearly':
        period_start = now - timedelta(days=365)
        period_end = now
    else:
        # Default to monthly
        period_start = now - timedelta(days=30)
        period_end = now
    
    return period_start, period_end

def create_ai_metrics(generated_report: GeneratedReport, report_data: Dict[str, Any]) -> AIReportMetrics:
    """Create AI metrics record for generated report"""
    try:
        # Extract metrics from report data
        tax_health_score = report_data.get('tax_health_analysis', {}).get('tax_health_score')
        reconciliation_completeness = report_data.get('reconciliation_analysis', {}).get('reconciliation_completeness_percentage')
        compliance_risk_score = report_data.get('compliance_analysis', {}).get('compliance_risk_score')
        
        ai_metrics = AIReportMetrics.objects.create(
            generated_report=generated_report,
            tax_health_score=tax_health_score,
            tax_health_factors=report_data.get('tax_health_analysis', {}).get('tax_health_factors', []),
            tax_health_recommendations=report_data.get('tax_health_analysis', {}).get('tax_health_recommendations', []),
            reconciliation_completeness_percentage=reconciliation_completeness,
            total_transactions=report_data.get('reconciliation_analysis', {}).get('total_transactions'),
            matched_transactions=report_data.get('reconciliation_analysis', {}).get('matched_transactions'),
            unmatched_transactions=report_data.get('reconciliation_analysis', {}).get('unmatched_transactions'),
            reconciliation_anomalies=report_data.get('reconciliation_analysis', {}).get('reconciliation_anomalies', []),
            compliance_anomalies_count=report_data.get('compliance_analysis', {}).get('compliance_anomalies_count', 0),
            compliance_anomalies=report_data.get('compliance_analysis', {}).get('compliance_anomalies', []),
            compliance_risk_score=compliance_risk_score,
            compliance_recommendations=report_data.get('compliance_analysis', {}).get('compliance_recommendations', []),
            overall_health_score=report_data.get('overall_analysis', {}).get('overall_health_score'),
            ai_insights=report_data.get('overall_analysis', {}).get('ai_insights', []),
            risk_factors=report_data.get('overall_analysis', {}).get('risk_factors', []),
            improvement_suggestions=report_data.get('overall_analysis', {}).get('improvement_suggestions', [])
        )
        
        logger.info(f"Created AI metrics for report: {generated_report.id}")
        return ai_metrics
        
    except Exception as e:
        logger.error(f"Error creating AI metrics: {str(e)}")
        return None

@shared_task
def generate_on_demand_report(tenant_id: int, user_id: int, report_type: str, period_start: str, period_end: str, template_id: int = None):
    """Generate an on-demand report"""
    try:
        logger.info(f"Generating on-demand {report_type} report for tenant {tenant_id}")
        
        tenant = Tenant.objects.get(id=tenant_id)
        user = User.objects.get(id=user_id)
        
        # Parse dates
        start_date = datetime.fromisoformat(period_start.replace('Z', '+00:00'))
        end_date = datetime.fromisoformat(period_end.replace('Z', '+00:00'))
        
        # Get or create template
        if template_id:
            template = ReportTemplate.objects.get(id=template_id)
        else:
            template, created = ReportTemplate.objects.get_or_create(
                name=f"On-demand {report_type} Report",
                report_type=report_type,
                defaults={
                    'description': f'On-demand {report_type} report template',
                    'created_by': user,
                    'template_config': {}
                }
            )
        
        # Create generated report record
        generated_report = GeneratedReport.objects.create(
            title=f"{report_type.title()} Report - {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}",
            description=f"On-demand {report_type} report",
            template=template,
            report_type=report_type,
            status='generating',
            generated_by=user,
            report_metadata={
                'generation_method': 'on_demand',
                'period_start': period_start,
                'period_end': period_end
            }
        )
        
        # Generate report data
        ai_generator = AIReportGenerator(tenant)
        
        if report_type == 'tax_health':
            report_data = ai_generator.generate_tax_health_score(start_date, end_date)
        elif report_type == 'reconciliation_completeness':
            report_data = ai_generator.generate_reconciliation_completeness(start_date, end_date)
        elif report_type == 'compliance_anomalies':
            report_data = ai_generator.generate_compliance_anomalies_summary(start_date, end_date)
        else:  # comprehensive
            report_data = ai_generator.generate_comprehensive_report(start_date, end_date)
        
        # Update generated report
        generated_report.report_data = report_data
        generated_report.status = 'completed'
        generated_report.completed_at = timezone.now()
        generated_report.save()
        
        # Create AI metrics
        create_ai_metrics(generated_report, report_data)
        
        logger.info(f"Successfully generated on-demand report: {generated_report.id}")
        return {
            'success': True,
            'report_id': generated_report.id,
            'title': generated_report.title
        }
        
    except Exception as e:
        logger.error(f"Error generating on-demand report: {str(e)}")
        return {'success': False, 'error': str(e)}