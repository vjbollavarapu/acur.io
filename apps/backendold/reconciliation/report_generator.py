"""
Reconciliation Report Generator

This module generates comprehensive reconciliation reports including:
- Matched transactions
- Unmatched transactions  
- Anomaly analysis
- Version history
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from decimal import Decimal
import json
import pandas as pd
from django.db.models import Q, Count, Avg, Sum
from django.utils import timezone
from django.template.loader import render_to_string
from django.http import HttpResponse
from django.conf import settings
import os
from .models import (
    ReconciliationJob, ReconciliationReport, ReconciliationVersion,
    AIMatch, AIExplanation, Transaction, MatchRule
)

logger = logging.getLogger(__name__)


class ReconciliationReportGenerator:
    """
    Generates comprehensive reconciliation reports
    """
    
    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        
    def generate_report(self, job: ReconciliationJob, report_type: str = 'standard', 
                       format: str = 'pdf') -> ReconciliationReport:
        """
        Generate a reconciliation report for a job
        """
        logger.info(f"Generating {report_type} report for job {job.id} in {format} format")
        
        # Get the latest version
        latest_version = ReconciliationVersion.objects.filter(
            reconciliation_job=job
        ).order_by('-version_number').first()
        
        if not latest_version:
            raise ValueError("No reconciliation data found for this job")
        
        # Generate report content
        report_data = self._generate_report_data(job, latest_version, report_type)
        
        # Create report record
        report = ReconciliationReport.objects.create(
            tenant_id=self.tenant_id,
            name=f"Reconciliation Report - {job.name}",
            report_type=report_type,
            version=1,
            reconciliation_job=job,
            summary=report_data['summary'],
            matched_transactions=report_data['matched_transactions'],
            unmatched_transactions=report_data['unmatched_transactions'],
            anomalies=report_data['anomalies'],
            report_format=format
        )
        
        # Generate file if requested
        if format != 'json':
            file_path = self._generate_report_file(report, report_data, format)
            report.report_file_path = file_path
            report.report_file_size = os.path.getsize(file_path) if os.path.exists(file_path) else 0
            report.save()
        
        logger.info(f"Report generated successfully: {report.id}")
        return report
    
    def _generate_report_data(self, job: ReconciliationJob, version: ReconciliationVersion, 
                             report_type: str) -> Dict[str, Any]:
        """Generate the data for the report"""
        
        # Get all matches for this job
        matches = AIMatch.objects.filter(
            tenant_id=self.tenant_id,
            source_transaction__import_record__reconciliation_jobs=job
        ).select_related('source_transaction', 'target_transaction', 'ai_model')
        
        # Get unmatched transactions
        unmatched_transactions = self._get_unmatched_transactions(job)
        
        # Get AI explanations
        explanations = AIExplanation.objects.filter(
            tenant_id=self.tenant_id,
            transaction__import_record__reconciliation_jobs=job
        ).select_related('transaction', 'ai_model')
        
        # Generate summary statistics
        summary = self._generate_summary_statistics(matches, unmatched_transactions, explanations)
        
        # Process matched transactions
        matched_transactions = self._process_matched_transactions(matches)
        
        # Process unmatched transactions
        unmatched_data = self._process_unmatched_transactions(unmatched_transactions, explanations)
        
        # Analyze anomalies
        anomalies = self._analyze_anomalies(matches, unmatched_transactions, explanations)
        
        return {
            'summary': summary,
            'matched_transactions': matched_transactions,
            'unmatched_transactions': unmatched_data,
            'anomalies': anomalies,
            'generated_at': timezone.now().isoformat(),
            'job_info': {
                'id': str(job.id),
                'name': job.name,
                'status': job.status,
                'created_at': job.created_at.isoformat(),
                'completed_at': job.completed_at.isoformat() if job.completed_at else None
            }
        }
    
    def _get_unmatched_transactions(self, job: ReconciliationJob) -> List[Transaction]:
        """Get all unmatched transactions for the job"""
        return Transaction.objects.filter(
            tenant_id=self.tenant_id,
            import_record__reconciliation_jobs=job,
            status__in=['unmatched', 'pending']
        ).select_related('import_record')
    
    def _generate_summary_statistics(self, matches: List[AIMatch], 
                                   unmatched_transactions: List[Transaction],
                                   explanations: List[AIExplanation]) -> Dict[str, Any]:
        """Generate summary statistics for the report"""
        
        total_transactions = len(matches) + len(unmatched_transactions)
        matched_count = len(matches)
        unmatched_count = len(unmatched_transactions)
        
        # Match type distribution
        match_types = {}
        confidence_scores = []
        
        for match in matches:
            match_type = match.match_type
            match_types[match_type] = match_types.get(match_type, 0) + 1
            confidence_scores.append(match.confidence_score)
        
        # Explanation severity distribution
        severity_counts = {}
        for explanation in explanations:
            severity = explanation.severity
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        # Amount analysis
        matched_amounts = [float(m.source_transaction.amount) for m in matches]
        unmatched_amounts = [float(tx.amount) for tx in unmatched_transactions]
        
        return {
            'total_transactions': total_transactions,
            'matched_transactions': matched_count,
            'unmatched_transactions': unmatched_count,
            'match_rate': (matched_count / total_transactions * 100) if total_transactions > 0 else 0,
            'match_types': match_types,
            'confidence_analysis': {
                'average_confidence': sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0,
                'high_confidence_matches': len([c for c in confidence_scores if c >= 0.8]),
                'medium_confidence_matches': len([c for c in confidence_scores if 0.6 <= c < 0.8]),
                'low_confidence_matches': len([c for c in confidence_scores if c < 0.6])
            },
            'explanation_severity': severity_counts,
            'amount_analysis': {
                'total_matched_amount': sum(matched_amounts),
                'total_unmatched_amount': sum(unmatched_amounts),
                'average_matched_amount': sum(matched_amounts) / len(matched_amounts) if matched_amounts else 0,
                'average_unmatched_amount': sum(unmatched_amounts) / len(unmatched_amounts) if unmatched_amounts else 0
            }
        }
    
    def _process_matched_transactions(self, matches: List[AIMatch]) -> List[Dict[str, Any]]:
        """Process matched transactions for the report"""
        matched_data = []
        
        for match in matches:
            source_tx = match.source_transaction
            target_tx = match.target_transaction
            
            matched_data.append({
                'match_id': str(match.id),
                'match_type': match.match_type,
                'confidence_score': match.confidence_score,
                'status': match.status,
                'source_transaction': {
                    'id': str(source_tx.id),
                    'transaction_id': source_tx.transaction_id,
                    'amount': float(source_tx.amount),
                    'date': source_tx.transaction_date.isoformat(),
                    'description': source_tx.description,
                    'account_number': source_tx.account_number,
                    'reference': source_tx.reference
                },
                'target_transaction': {
                    'id': str(target_tx.id),
                    'transaction_id': target_tx.transaction_id,
                    'amount': float(target_tx.amount),
                    'date': target_tx.transaction_date.isoformat(),
                    'description': target_tx.description,
                    'account_number': target_tx.account_number,
                    'reference': target_tx.reference
                },
                'similarity_scores': match.similarity_scores,
                'matching_factors': match.matching_factors,
                'created_at': match.created_at.isoformat(),
                'reviewed_by': match.reviewed_by.get_full_name() if match.reviewed_by else None,
                'reviewed_at': match.reviewed_at.isoformat() if match.reviewed_at else None
            })
        
        return matched_data
    
    def _process_unmatched_transactions(self, unmatched_transactions: List[Transaction], 
                                      explanations: List[AIExplanation]) -> List[Dict[str, Any]]:
        """Process unmatched transactions for the report"""
        unmatched_data = []
        
        # Create explanation lookup
        explanation_lookup = {exp.transaction.id: exp for exp in explanations}
        
        for tx in unmatched_transactions:
            explanation = explanation_lookup.get(tx.id)
            
            unmatched_data.append({
                'transaction_id': str(tx.id),
                'original_transaction_id': tx.transaction_id,
                'amount': float(tx.amount),
                'date': tx.transaction_date.isoformat(),
                'description': tx.description,
                'account_number': tx.account_number,
                'reference': tx.reference,
                'status': tx.status,
                'explanation': {
                    'type': explanation.explanation_type if explanation else None,
                    'title': explanation.title if explanation else None,
                    'description': explanation.description if explanation else None,
                    'severity': explanation.severity if explanation else None,
                    'suggested_actions': explanation.suggested_actions if explanation else []
                } if explanation else None,
                'created_at': tx.created_at.isoformat()
            })
        
        return unmatched_data
    
    def _analyze_anomalies(self, matches: List[AIMatch], 
                          unmatched_transactions: List[Transaction],
                          explanations: List[AIExplanation]) -> List[Dict[str, Any]]:
        """Analyze and identify anomalies in the reconciliation"""
        anomalies = []
        
        # Analyze confidence score distribution
        confidence_scores = [m.confidence_score for m in matches]
        if confidence_scores:
            avg_confidence = sum(confidence_scores) / len(confidence_scores)
            low_confidence_matches = [m for m in matches if m.confidence_score < 0.6]
            
            if len(low_confidence_matches) > len(matches) * 0.1:  # More than 10% low confidence
                anomalies.append({
                    'type': 'low_confidence_pattern',
                    'severity': 'medium',
                    'title': 'High Number of Low Confidence Matches',
                    'description': f"{len(low_confidence_matches)} matches have confidence scores below 0.6",
                    'impact': 'May indicate data quality issues or need for rule refinement',
                    'recommendations': [
                        'Review and refine matching rules',
                        'Improve data quality in source systems',
                        'Consider additional matching criteria'
                    ]
                })
        
        # Analyze unmatched transaction patterns
        unmatched_amounts = [float(tx.amount) for tx in unmatched_transactions]
        if unmatched_amounts:
            large_unmatched = [tx for tx in unmatched_transactions if float(tx.amount) > 10000]
            if large_unmatched:
                anomalies.append({
                    'type': 'large_unmatched_amounts',
                    'severity': 'high',
                    'title': 'Large Unmatched Transactions',
                    'description': f"{len(large_unmatched)} unmatched transactions exceed $10,000",
                    'impact': 'High-value transactions require immediate attention',
                    'recommendations': [
                        'Manually review large unmatched transactions',
                        'Check for timing differences in large payments',
                        'Verify bank reconciliation for high-value items'
                    ]
                })
        
        # Analyze explanation patterns
        explanation_types = {}
        for exp in explanations:
            exp_type = exp.explanation_type
            explanation_types[exp_type] = explanation_types.get(exp_type, 0) + 1
        
        for exp_type, count in explanation_types.items():
            if count > len(explanations) * 0.2:  # More than 20% of explanations
                anomalies.append({
                    'type': f'high_{exp_type}_rate',
                    'severity': 'medium',
                    'title': f'High Rate of {exp_type.replace("_", " ").title()}',
                    'description': f"{count} transactions ({count/len(explanations)*100:.1f}%) have {exp_type.replace('_', ' ')} issues",
                    'impact': 'Indicates systematic data quality or process issues',
                    'recommendations': self._get_recommendations_for_explanation_type(exp_type)
                })
        
        # Analyze date patterns
        recent_unmatched = [tx for tx in unmatched_transactions 
                           if (timezone.now().date() - tx.transaction_date).days <= 7]
        if len(recent_unmatched) > len(unmatched_transactions) * 0.5:
            anomalies.append({
                'type': 'recent_unmatched_pattern',
                'severity': 'low',
                'title': 'High Rate of Recent Unmatched Transactions',
                'description': f"{len(recent_unmatched)} unmatched transactions are from the last 7 days",
                'impact': 'May indicate timing differences or processing delays',
                'recommendations': [
                    'Check for timing differences between systems',
                    'Verify data synchronization schedules',
                    'Consider extending matching date tolerance for recent transactions'
                ]
            })
        
        return anomalies
    
    def _get_recommendations_for_explanation_type(self, exp_type: str) -> List[str]:
        """Get recommendations based on explanation type"""
        recommendations = {
            'no_match': [
                'Review matching criteria and rules',
                'Check for data completeness in both systems',
                'Consider expanding tolerance ranges'
            ],
            'low_confidence': [
                'Improve data quality in source systems',
                'Refine matching rules for better accuracy',
                'Add additional matching criteria'
            ],
            'multiple_matches': [
                'Implement more specific matching criteria',
                'Add priority rules for multiple matches',
                'Review transaction uniqueness'
            ],
            'anomaly': [
                'Investigate data quality issues',
                'Check for system integration problems',
                'Verify transaction processing workflows'
            ],
            'rule_violation': [
                'Fix data quality issues in source systems',
                'Update data validation rules',
                'Improve data entry processes'
            ]
        }
        
        return recommendations.get(exp_type, ['Review and investigate the issue'])
    
    def _generate_report_file(self, report: ReconciliationReport, report_data: Dict[str, Any], 
                             format: str) -> str:
        """Generate the actual report file"""
        
        if format == 'excel':
            return self._generate_excel_report(report, report_data)
        elif format == 'csv':
            return self._generate_csv_report(report, report_data)
        elif format == 'pdf':
            return self._generate_pdf_report(report, report_data)
        else:
            raise ValueError(f"Unsupported report format: {format}")
    
    def _generate_excel_report(self, report: ReconciliationReport, report_data: Dict[str, Any]) -> str:
        """Generate Excel report"""
        file_path = f"/tmp/reconciliation_report_{report.id}.xlsx"
        
        with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
            # Summary sheet
            summary_df = pd.DataFrame([report_data['summary']])
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
            # Matched transactions sheet
            if report_data['matched_transactions']:
                matched_df = pd.DataFrame(report_data['matched_transactions'])
                matched_df.to_excel(writer, sheet_name='Matched Transactions', index=False)
            
            # Unmatched transactions sheet
            if report_data['unmatched_transactions']:
                unmatched_df = pd.DataFrame(report_data['unmatched_transactions'])
                unmatched_df.to_excel(writer, sheet_name='Unmatched Transactions', index=False)
            
            # Anomalies sheet
            if report_data['anomalies']:
                anomalies_df = pd.DataFrame(report_data['anomalies'])
                anomalies_df.to_excel(writer, sheet_name='Anomalies', index=False)
        
        return file_path
    
    def _generate_csv_report(self, report: ReconciliationReport, report_data: Dict[str, Any]) -> str:
        """Generate CSV report"""
        file_path = f"/tmp/reconciliation_report_{report.id}.csv"
        
        # Combine all data into a single CSV
        all_data = []
        
        # Add matched transactions
        for match in report_data['matched_transactions']:
            all_data.append({
                'Type': 'Matched',
                'Match ID': match['match_id'],
                'Confidence': match['confidence_score'],
                'Source Transaction ID': match['source_transaction']['transaction_id'],
                'Source Amount': match['source_transaction']['amount'],
                'Source Date': match['source_transaction']['date'],
                'Source Description': match['source_transaction']['description'],
                'Target Transaction ID': match['target_transaction']['transaction_id'],
                'Target Amount': match['target_transaction']['amount'],
                'Target Date': match['target_transaction']['date'],
                'Target Description': match['target_transaction']['description']
            })
        
        # Add unmatched transactions
        for tx in report_data['unmatched_transactions']:
            all_data.append({
                'Type': 'Unmatched',
                'Match ID': '',
                'Confidence': '',
                'Source Transaction ID': tx['original_transaction_id'],
                'Source Amount': tx['amount'],
                'Source Date': tx['date'],
                'Source Description': tx['description'],
                'Target Transaction ID': '',
                'Target Amount': '',
                'Target Date': '',
                'Target Description': ''
            })
        
        df = pd.DataFrame(all_data)
        df.to_csv(file_path, index=False)
        
        return file_path
    
    def _generate_pdf_report(self, report: ReconciliationReport, report_data: Dict[str, Any]) -> str:
        """Generate PDF report"""
        # This would use a PDF generation library like ReportLab or WeasyPrint
        # For now, we'll create a simple HTML template that can be converted to PDF
        
        html_content = render_to_string('reconciliation/report_template.html', {
            'report': report,
            'report_data': report_data,
            'generated_at': timezone.now()
        })
        
        file_path = f"/tmp/reconciliation_report_{report.id}.html"
        with open(file_path, 'w') as f:
            f.write(html_content)
        
        # In a real implementation, you would convert HTML to PDF here
        # using libraries like WeasyPrint or wkhtmltopdf
        
        return file_path


def generate_reconciliation_report(job_id: str, tenant_id: str, 
                                  report_type: str = 'standard', 
                                  format: str = 'pdf') -> ReconciliationReport:
    """
    Convenience function to generate a reconciliation report
    """
    try:
        job = ReconciliationJob.objects.get(id=job_id, tenant_id=tenant_id)
        generator = ReconciliationReportGenerator(tenant_id)
        return generator.generate_report(job, report_type, format)
    except ReconciliationJob.DoesNotExist:
        raise ValueError("Reconciliation job not found")
    except Exception as e:
        logger.error(f"Error generating reconciliation report: {str(e)}")
        raise
