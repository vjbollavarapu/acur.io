import logging
import json
import os
from datetime import datetime
from typing import Dict, Any, Optional
from django.conf import settings
from django.http import HttpResponse
from django.utils import timezone

from .models import GeneratedReport, ReportExport

logger = logging.getLogger(__name__)

class ReportExportService:
    """Service for exporting reports to various formats"""
    
    def __init__(self):
        self.logger = logger
        self.export_dir = getattr(settings, 'REPORT_EXPORT_DIR', '/tmp/report_exports')
        self.ensure_export_dir()
    
    def ensure_export_dir(self):
        """Ensure export directory exists"""
        if not os.path.exists(self.export_dir):
            os.makedirs(self.export_dir, exist_ok=True)
    
    def export_to_pdf(self, generated_report: GeneratedReport, filename_prefix: str = 'report') -> str:
        """Export report to PDF format"""
        try:
            filename = f"{filename_prefix}_{generated_report.id}_{timezone.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            filepath = os.path.join(self.export_dir, filename)
            
            # In a real implementation, you would use libraries like:
            # - ReportLab for PDF generation
            # - WeasyPrint for HTML to PDF conversion
            # - wkhtmltopdf for web-based PDF generation
            
            # For now, create a simple text-based PDF placeholder
            pdf_content = self._generate_pdf_content(generated_report)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(pdf_content)
            
            # Create export record
            export_record = ReportExport.objects.create(
                generated_report=generated_report,
                export_format='pdf',
                file_path=filepath,
                file_size=os.path.getsize(filepath),
                exported_by=generated_report.generated_by
            )
            
            self.logger.info(f"PDF report exported: {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Error exporting to PDF: {str(e)}")
            raise
    
    def export_to_excel(self, generated_report: GeneratedReport, filename_prefix: str = 'report') -> str:
        """Export report to Excel format"""
        try:
            filename = f"{filename_prefix}_{generated_report.id}_{timezone.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            filepath = os.path.join(self.export_dir, filename)
            
            # In a real implementation, you would use openpyxl or xlsxwriter
            # For now, create a simple CSV placeholder
            excel_content = self._generate_excel_content(generated_report)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(excel_content)
            
            # Create export record
            export_record = ReportExport.objects.create(
                generated_report=generated_report,
                export_format='excel',
                file_path=filepath,
                file_size=os.path.getsize(filepath),
                exported_by=generated_report.generated_by
            )
            
            self.logger.info(f"Excel report exported: {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Error exporting to Excel: {str(e)}")
            raise
    
    def export_to_json(self, generated_report: GeneratedReport, filename_prefix: str = 'report') -> str:
        """Export report to JSON format"""
        try:
            filename = f"{filename_prefix}_{generated_report.id}_{timezone.now().strftime('%Y%m%d_%H%M%S')}.json"
            filepath = os.path.join(self.export_dir, filename)
            
            # Export the complete report data as JSON
            export_data = {
                'report_metadata': {
                    'id': generated_report.id,
                    'title': generated_report.title,
                    'description': generated_report.description,
                    'report_type': generated_report.report_type,
                    'generated_at': generated_report.generated_at.isoformat(),
                    'generated_by': generated_report.generated_by.email if generated_report.generated_by else None,
                    'tenant_name': generated_report.report_data.get('tenant_name', 'Unknown'),
                    'period_start': generated_report.report_data.get('period_start'),
                    'period_end': generated_report.report_data.get('period_end'),
                },
                'report_data': generated_report.report_data,
                'ai_metrics': self._get_ai_metrics_data(generated_report)
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, default=str)
            
            # Create export record
            export_record = ReportExport.objects.create(
                generated_report=generated_report,
                export_format='json',
                file_path=filepath,
                file_size=os.path.getsize(filepath),
                exported_by=generated_report.generated_by
            )
            
            self.logger.info(f"JSON report exported: {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Error exporting to JSON: {str(e)}")
            raise
    
    def export_to_csv(self, generated_report: GeneratedReport, filename_prefix: str = 'report') -> str:
        """Export report to CSV format"""
        try:
            filename = f"{filename_prefix}_{generated_report.id}_{timezone.now().strftime('%Y%m%d_%H%M%S')}.csv"
            filepath = os.path.join(self.export_dir, filename)
            
            csv_content = self._generate_csv_content(generated_report)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(csv_content)
            
            # Create export record
            export_record = ReportExport.objects.create(
                generated_report=generated_report,
                export_format='csv',
                file_path=filepath,
                file_size=os.path.getsize(filepath),
                exported_by=generated_report.generated_by
            )
            
            self.logger.info(f"CSV report exported: {filepath}")
            return filepath
            
        except Exception as e:
            self.logger.error(f"Error exporting to CSV: {str(e)}")
            raise
    
    def get_export_response(self, export_record: ReportExport) -> HttpResponse:
        """Get HTTP response for downloading exported file"""
        try:
            if not os.path.exists(export_record.file_path):
                raise FileNotFoundError(f"Export file not found: {export_record.file_path}")
            
            with open(export_record.file_path, 'rb') as f:
                content = f.read()
            
            # Update download count
            export_record.download_count += 1
            export_record.last_downloaded_at = timezone.now()
            export_record.save()
            
            # Determine content type
            content_types = {
                'pdf': 'application/pdf',
                'excel': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                'json': 'application/json',
                'csv': 'text/csv'
            }
            
            response = HttpResponse(content, content_type=content_types.get(export_record.export_format, 'application/octet-stream'))
            response['Content-Disposition'] = f'attachment; filename="{os.path.basename(export_record.file_path)}"'
            
            return response
            
        except Exception as e:
            self.logger.error(f"Error getting export response: {str(e)}")
            raise
    
    def _generate_pdf_content(self, generated_report: GeneratedReport) -> str:
        """Generate PDF content (placeholder implementation)"""
        report_data = generated_report.report_data
        
        content = f"""
ACURIO AI-DRIVEN REPORT
========================

Report Title: {generated_report.title}
Generated: {generated_report.generated_at.strftime('%Y-%m-%d %H:%M:%S')}
Report Type: {generated_report.report_type.upper()}

SUMMARY
=======
"""
        
        if 'summary' in report_data:
            summary = report_data['summary']
            content += f"""
Tax Health Score: {summary.get('tax_health_score', 'N/A')}%
Reconciliation Completeness: {summary.get('reconciliation_completeness', 'N/A')}%
Compliance Risk Score: {summary.get('compliance_risk_score', 'N/A')}%
Overall Health Score: {summary.get('overall_health_score', 'N/A')}%
Total Anomalies: {summary.get('total_anomalies', 0)}
Total Recommendations: {summary.get('total_recommendations', 0)}
"""
        
        if 'tax_health_analysis' in report_data:
            tax_analysis = report_data['tax_health_analysis']
            content += f"""
TAX HEALTH ANALYSIS
==================
Tax Health Score: {tax_analysis.get('tax_health_score', 'N/A')}%

Factors:
"""
            for factor in tax_analysis.get('tax_health_factors', []):
                content += f"- {factor.get('factor', 'Unknown')}: {factor.get('description', 'No description')}\n"
            
            content += "\nRecommendations:\n"
            for rec in tax_analysis.get('tax_health_recommendations', []):
                content += f"- {rec.get('recommendation', 'No recommendation')}\n"
        
        if 'reconciliation_analysis' in report_data:
            recon_analysis = report_data['reconciliation_analysis']
            content += f"""
RECONCILIATION ANALYSIS
======================
Completeness: {recon_analysis.get('reconciliation_completeness_percentage', 'N/A')}%
Total Transactions: {recon_analysis.get('total_transactions', 0)}
Matched Transactions: {recon_analysis.get('matched_transactions', 0)}
Unmatched Transactions: {recon_analysis.get('unmatched_transactions', 0)}

Anomalies:
"""
            for anomaly in recon_analysis.get('reconciliation_anomalies', []):
                content += f"- {anomaly.get('type', 'Unknown')}: {anomaly.get('description', 'No description')}\n"
        
        if 'compliance_analysis' in report_data:
            compliance_analysis = report_data['compliance_analysis']
            content += f"""
COMPLIANCE ANALYSIS
==================
Risk Score: {compliance_analysis.get('compliance_risk_score', 'N/A')}%
Anomalies Count: {compliance_analysis.get('compliance_anomalies_count', 0)}

Anomalies:
"""
            for anomaly in compliance_analysis.get('compliance_anomalies', []):
                content += f"- {anomaly.get('type', 'Unknown')}: {anomaly.get('description', 'No description')}\n"
        
        content += f"""
Generated by Acurio AI Reporting System
Report ID: {generated_report.id}
"""
        
        return content
    
    def _generate_excel_content(self, generated_report: GeneratedReport) -> str:
        """Generate Excel content (CSV placeholder)"""
        report_data = generated_report.report_data
        
        content = "Report Title,Generated Date,Report Type,Tax Health Score,Reconciliation Completeness,Compliance Risk Score,Overall Health Score\n"
        
        summary = report_data.get('summary', {})
        content += f'"{generated_report.title}",{generated_report.generated_at.strftime("%Y-%m-%d %H:%M:%S")},{generated_report.report_type},{summary.get("tax_health_score", "N/A")},{summary.get("reconciliation_completeness", "N/A")},{summary.get("compliance_risk_score", "N/A")},{summary.get("overall_health_score", "N/A")}\n'
        
        # Add detailed data sections
        if 'tax_health_analysis' in report_data:
            content += "\nTax Health Factors\nFactor,Impact,Description,Score Impact\n"
            for factor in report_data['tax_health_analysis'].get('tax_health_factors', []):
                content += f'"{factor.get("factor", "")}","{factor.get("impact", "")}","{factor.get("description", "")}",{factor.get("score_impact", 0)}\n'
        
        if 'reconciliation_analysis' in report_data:
            content += "\nReconciliation Anomalies\nType,Severity,Description,Recommendation\n"
            for anomaly in report_data['reconciliation_analysis'].get('reconciliation_anomalies', []):
                content += f'"{anomaly.get("type", "")}","{anomaly.get("severity", "")}","{anomaly.get("description", "")}","{anomaly.get("recommendation", "")}"\n'
        
        if 'compliance_analysis' in report_data:
            content += "\nCompliance Anomalies\nType,Severity,Description,Date,Recommendation\n"
            for anomaly in report_data['compliance_analysis'].get('compliance_anomalies', []):
                content += f'"{anomaly.get("type", "")}","{anomaly.get("severity", "")}","{anomaly.get("description", "")}","{anomaly.get("date", "")}","{anomaly.get("recommendation", "")}"\n'
        
        return content
    
    def _generate_csv_content(self, generated_report: GeneratedReport) -> str:
        """Generate CSV content"""
        # For CSV, we'll create a simplified version
        report_data = generated_report.report_data
        
        content = "Metric,Value\n"
        content += f"Report Title,{generated_report.title}\n"
        content += f"Generated Date,{generated_report.generated_at.strftime('%Y-%m-%d %H:%M:%S')}\n"
        content += f"Report Type,{generated_report.report_type}\n"
        
        summary = report_data.get('summary', {})
        content += f"Tax Health Score,{summary.get('tax_health_score', 'N/A')}\n"
        content += f"Reconciliation Completeness,{summary.get('reconciliation_completeness', 'N/A')}\n"
        content += f"Compliance Risk Score,{summary.get('compliance_risk_score', 'N/A')}\n"
        content += f"Overall Health Score,{summary.get('overall_health_score', 'N/A')}\n"
        content += f"Total Anomalies,{summary.get('total_anomalies', 0)}\n"
        content += f"Total Recommendations,{summary.get('total_recommendations', 0)}\n"
        
        return content
    
    def _get_ai_metrics_data(self, generated_report: GeneratedReport) -> Optional[Dict[str, Any]]:
        """Get AI metrics data if available"""
        try:
            if hasattr(generated_report, 'ai_metrics'):
                ai_metrics = generated_report.ai_metrics
                return {
                    'tax_health_score': ai_metrics.tax_health_score,
                    'reconciliation_completeness_percentage': ai_metrics.reconciliation_completeness_percentage,
                    'compliance_risk_score': ai_metrics.compliance_risk_score,
                    'overall_health_score': ai_metrics.overall_health_score,
                    'ai_insights': ai_metrics.ai_insights,
                    'risk_factors': ai_metrics.risk_factors,
                    'improvement_suggestions': ai_metrics.improvement_suggestions
                }
        except Exception as e:
            self.logger.warning(f"Could not get AI metrics: {str(e)}")
        
        return None
    
    def cleanup_old_exports(self, days_old: int = 30):
        """Clean up old export files"""
        try:
            cutoff_date = timezone.now() - timezone.timedelta(days=days_old)
            old_exports = ReportExport.objects.filter(exported_at__lt=cutoff_date)
            
            cleaned_count = 0
            for export_record in old_exports:
                try:
                    if os.path.exists(export_record.file_path):
                        os.remove(export_record.file_path)
                    export_record.delete()
                    cleaned_count += 1
                except Exception as e:
                    self.logger.warning(f"Could not clean up export file {export_record.file_path}: {str(e)}")
            
            self.logger.info(f"Cleaned up {cleaned_count} old export files")
            return cleaned_count
            
        except Exception as e:
            self.logger.error(f"Error cleaning up old exports: {str(e)}")
            return 0
