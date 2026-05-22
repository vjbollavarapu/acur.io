"""
Compliance Celery Tasks

Background tasks for compliance checks and tax report generation.
"""

from celery import shared_task
from django.utils import timezone
from .models import ComplianceCheck, TaxReport, TaxCalculation
from .ai_compliance import AIComplianceChecker
from .tax_engine import TaxCalculationEngine
from .utils import get_transaction_data_for_period


@shared_task(bind=True)
def run_compliance_check(self, check_id, check_type, jurisdiction_id, 
                        reporting_period_start, reporting_period_end, 
                        data_source, include_recommendations):
    """
    Run AI-powered compliance check
    """
    try:
        check = ComplianceCheck.objects.get(id=check_id)
        check.status = 'running'
        check.save()
        
        # Update task progress
        self.update_state(state='PROGRESS', meta={'current': 0, 'total': 100, 'status': 'Initializing...'})
        
        # Get jurisdiction
        from .models import TaxJurisdiction
        jurisdiction = TaxJurisdiction.objects.get(id=jurisdiction_id)
        
        # Initialize AI compliance checker
        ai_checker = AIComplianceChecker(jurisdiction)
        
        # Update progress
        self.update_state(state='PROGRESS', meta={'current': 20, 'total': 100, 'status': 'Loading data...'})
        
        # Get transaction data for the period
        transactions = get_transaction_data_for_period(
            check.tenant,
            reporting_period_start,
            reporting_period_end,
            data_source
        )
        
        # Update progress
        self.update_state(state='PROGRESS', meta={'current': 40, 'total': 100, 'status': 'Running AI analysis...'})
        
        # Run appropriate compliance check
        if check_type == 'vat':
            result = ai_checker.check_vat_compliance({}, transactions)
        elif check_type == 'gst':
            result = ai_checker.check_gst_compliance({}, transactions)
        elif check_type == 'income_tax':
            result = ai_checker.check_income_tax_compliance({}, transactions)
        elif check_type == 'payroll':
            result = ai_checker.check_payroll_tax_compliance({}, transactions)
        else:
            result = {
                'compliance_score': 0,
                'issues_found': [{'type': 'unsupported_check_type', 'message': f'Unsupported check type: {check_type}'}],
                'recommendations': ['Contact support for this check type'],
                'check_type': check_type
            }
        
        # Update progress
        self.update_state(state='PROGRESS', meta={'current': 80, 'total': 100, 'status': 'Saving results...'})
        
        # Update check record
        check.status = 'completed' if result['compliance_score'] >= 80 else 'failed'
        check.result_data = result
        check.issues_found = result.get('issues_found', [])
        check.recommendations = result.get('recommendations', []) if include_recommendations else []
        check.save()
        
        # Update final progress
        self.update_state(
            state='SUCCESS',
            meta={
                'current': 100,
                'total': 100,
                'status': 'Compliance check completed',
                'compliance_score': result['compliance_score'],
                'issues_found': len(result.get('issues_found', []))
            }
        )
        
        return {
            'check_id': str(check_id),
            'status': 'completed',
            'compliance_score': result['compliance_score'],
            'issues_found': len(result.get('issues_found', [])),
            'recommendations_count': len(result.get('recommendations', []))
        }
        
    except Exception as e:
        # Update check record with error
        try:
            check = ComplianceCheck.objects.get(id=check_id)
            check.status = 'failed'
            check.result_data = {'error': str(e)}
            check.save()
        except:
            pass
        
        self.update_state(
            state='FAILURE',
            meta={'error': str(e)}
        )
        raise


@shared_task(bind=True)
def generate_tax_report(self, report_id, report_type, jurisdiction_id,
                       reporting_period_start, reporting_period_end,
                       include_calculations, format_type):
    """
    Generate tax report with calculations
    """
    try:
        report = TaxReport.objects.get(id=report_id)
        report.status = 'calculated'
        report.save()
        
        # Update task progress
        self.update_state(state='PROGRESS', meta={'current': 0, 'total': 100, 'status': 'Initializing...'})
        
        # Get jurisdiction
        from .models import TaxJurisdiction
        jurisdiction = TaxJurisdiction.objects.get(id=jurisdiction_id)
        
        # Initialize tax calculation engine
        tax_engine = TaxCalculationEngine(jurisdiction)
        
        # Update progress
        self.update_state(state='PROGRESS', meta={'current': 20, 'total': 100, 'status': 'Loading transaction data...'})
        
        # Get transaction data for the period
        transactions = get_transaction_data_for_period(
            report.tenant,
            reporting_period_start,
            reporting_period_end,
            'all'
        )
        
        # Update progress
        self.update_state(state='PROGRESS', meta={'current': 40, 'total': 100, 'status': 'Calculating taxes...'})
        
        # Generate tax report
        report_data = tax_engine.generate_tax_report(
            report_type,
            reporting_period_start,
            reporting_period_end,
            transactions
        )
        
        # Update progress
        self.update_state(state='PROGRESS', meta={'current': 60, 'total': 100, 'status': 'Saving calculations...'})
        
        # Save calculations if requested
        if include_calculations:
            for calculation in report_data['calculations']:
                TaxCalculation.objects.create(
                    tax_report=report,
                    calculation_type='tax_liability',
                    description=f"Tax calculation for transaction {calculation['transaction_id']}",
                    base_amount=calculation['base_amount'],
                    rate=0,  # Will be calculated from applied rules
                    calculated_amount=calculation['tax_amount'],
                    calculation_logic=calculation
                )
        
        # Update progress
        self.update_state(state='PROGRESS', meta={'current': 80, 'total': 100, 'status': 'Generating report...'})
        
        # Update report record
        report.report_data = report_data
        report.calculations = report_data['calculations'] if include_calculations else []
        report.status = 'calculated'
        report.save()
        
        # Generate report file if format is specified
        if format_type in ['pdf', 'excel']:
            report_file = generate_report_file(report, format_type)
            if report_file:
                report.file_path = report_file
                report.save()
        
        # Update final progress
        self.update_state(
            state='SUCCESS',
            meta={
                'current': 100,
                'total': 100,
                'status': 'Tax report generated successfully',
                'total_tax': float(report_data['summary']['total_tax_amount']),
                'calculations_count': len(report_data['calculations'])
            }
        )
        
        return {
            'report_id': str(report_id),
            'status': 'completed',
            'total_tax_amount': float(report_data['summary']['total_tax_amount']),
            'calculations_count': len(report_data['calculations']),
            'format': format_type
        }
        
    except Exception as e:
        # Update report record with error
        try:
            report = TaxReport.objects.get(id=report_id)
            report.status = 'failed'
            report.report_data = {'error': str(e)}
            report.save()
        except:
            pass
        
        self.update_state(
            state='FAILURE',
            meta={'error': str(e)}
        )
        raise


@shared_task
def schedule_compliance_checks():
    """
    Run scheduled compliance checks
    """
    from .models import ComplianceCheck
    
    # Get all scheduled checks that are due
    due_checks = ComplianceCheck.objects.filter(
        is_scheduled=True,
        next_run__lte=timezone.now(),
        status__in=['pending', 'completed']
    )
    
    for check in due_checks:
        # Update next run time
        if check.schedule_cron:
            # In a real implementation, you would parse the cron expression
            # and calculate the next run time
            from datetime import timedelta
            check.next_run = timezone.now() + timedelta(days=1)
            check.save()
        
        # Run the check
        run_compliance_check.delay(
            str(check.id),
            check.check_type,
            check.workflow.jurisdiction.id if check.workflow else 1,
            timezone.now().date(),
            timezone.now().date(),
            'scheduled',
            True
        )
    
    return f"Started {due_checks.count()} scheduled compliance checks"


def generate_report_file(report, format_type):
    """
    Generate report file in specified format
    """
    try:
        if format_type == 'pdf':
            return generate_pdf_report(report)
        elif format_type == 'excel':
            return generate_excel_report(report)
        else:
            return None
    except Exception as e:
        print(f"Error generating {format_type} report: {str(e)}")
        return None


def generate_pdf_report(report):
    """
    Generate PDF report (placeholder implementation)
    """
    # In a real implementation, you would use a library like ReportLab
    # to generate a proper PDF report
    import os
    from django.conf import settings
    
    filename = f"tax_report_{report.id}.pdf"
    filepath = os.path.join(settings.MEDIA_ROOT, 'reports', filename)
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    # Create a simple text file as placeholder
    with open(filepath, 'w') as f:
        f.write(f"Tax Report: {report.name}\n")
        f.write(f"Report Type: {report.report_type}\n")
        f.write(f"Jurisdiction: {report.jurisdiction.name}\n")
        f.write(f"Period: {report.reporting_period_start} to {report.reporting_period_end}\n")
        f.write(f"Generated: {timezone.now()}\n")
    
    return f"reports/{filename}"


def generate_excel_report(report):
    """
    Generate Excel report (placeholder implementation)
    """
    # In a real implementation, you would use openpyxl or xlsxwriter
    # to generate a proper Excel report
    import os
    from django.conf import settings
    
    filename = f"tax_report_{report.id}.xlsx"
    filepath = os.path.join(settings.MEDIA_ROOT, 'reports', filename)
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    # Create a simple text file as placeholder
    with open(filepath, 'w') as f:
        f.write(f"Tax Report: {report.name}\n")
        f.write(f"Report Type: {report.report_type}\n")
        f.write(f"Jurisdiction: {report.jurisdiction.name}\n")
        f.write(f"Period: {report.reporting_period_start} to {report.reporting_period_end}\n")
        f.write(f"Generated: {timezone.now()}\n")
    
    return f"reports/{filename}"
