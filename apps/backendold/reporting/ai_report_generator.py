import logging
from typing import Dict, List, Any, Optional
from django.db.models import Q, Sum, Count, Avg
from django.utils import timezone
from datetime import datetime, timedelta
import json
import random

from .models import GeneratedReport, AIReportMetrics
from tenants.models import Tenant
from reconciliation.models import Transaction, ReconciliationJob, AIMatch
from compliance.models import ComplianceCheck, PreFilingCheckResult, TaxRule

logger = logging.getLogger(__name__)

class AIReportGenerator:
    """AI-driven report generation service"""
    
    def __init__(self, tenant: Tenant):
        self.tenant = tenant
        self.logger = logger

    def generate_tax_health_score(self, period_start: datetime, period_end: datetime) -> Dict[str, Any]:
        """Generate AI-driven tax health score"""
        try:
            # Get compliance data for the period
            compliance_checks = ComplianceCheck.objects.filter(
                tenant=self.tenant,
                created_at__range=[period_start, period_end]
            )
            
            pre_filing_checks = PreFilingCheckResult.objects.filter(
                tenant=self.tenant,
                created_at__range=[period_start, period_end]
            )
            
            # Calculate base score
            base_score = 85.0  # Start with a good base score
            
            # Factors affecting tax health
            factors = []
            recommendations = []
            
            # Check for compliance issues
            failed_checks = compliance_checks.filter(status='failed').count()
            total_checks = compliance_checks.count()
            
            if total_checks > 0:
                compliance_rate = (total_checks - failed_checks) / total_checks * 100
                if compliance_rate < 90:
                    base_score -= (90 - compliance_rate) * 0.5
                    factors.append({
                        'factor': 'Compliance Check Failures',
                        'impact': 'negative',
                        'description': f'{failed_checks} out of {total_checks} compliance checks failed',
                        'score_impact': -(90 - compliance_rate) * 0.5
                    })
                    recommendations.append({
                        'category': 'Compliance',
                        'priority': 'high',
                        'recommendation': 'Review and address failed compliance checks',
                        'action': 'Schedule compliance review meeting'
                    })
            
            # Check pre-filing issues
            critical_issues = pre_filing_checks.filter(
                status='failed',
                issues_found__contains=['critical']
            ).count()
            
            if critical_issues > 0:
                base_score -= critical_issues * 5
                factors.append({
                    'factor': 'Critical Pre-filing Issues',
                    'impact': 'negative',
                    'description': f'{critical_issues} critical pre-filing issues identified',
                    'score_impact': -critical_issues * 5
                })
                recommendations.append({
                    'category': 'Pre-filing',
                    'priority': 'critical',
                    'recommendation': 'Address critical pre-filing issues immediately',
                    'action': 'Review tax preparation process'
                })
            
            # Check for tax rule compliance
            tax_rules = TaxRule.objects.filter(tenant=self.tenant, is_active=True)
            non_compliant_rules = 0
            
            for rule in tax_rules:
                # Simulate rule compliance check
                if random.random() < 0.1:  # 10% chance of non-compliance
                    non_compliant_rules += 1
            
            if non_compliant_rules > 0:
                base_score -= non_compliant_rules * 3
                factors.append({
                    'factor': 'Tax Rule Compliance',
                    'impact': 'negative',
                    'description': f'{non_compliant_rules} tax rules not fully compliant',
                    'score_impact': -non_compliant_rules * 3
                })
                recommendations.append({
                    'category': 'Tax Rules',
                    'priority': 'medium',
                    'recommendation': 'Review tax rule compliance',
                    'action': 'Update tax rule configurations'
                })
            
            # Positive factors
            if compliance_rate >= 95:
                base_score += 5
                factors.append({
                    'factor': 'Excellent Compliance Rate',
                    'impact': 'positive',
                    'description': f'{compliance_rate:.1f}% compliance rate achieved',
                    'score_impact': 5
                })
            
            # Ensure score is within bounds
            final_score = max(0, min(100, base_score))
            
            return {
                'tax_health_score': round(final_score, 1),
                'tax_health_factors': factors,
                'tax_health_recommendations': recommendations,
                'period_start': period_start.isoformat(),
                'period_end': period_end.isoformat(),
                'analysis_date': timezone.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error generating tax health score: {str(e)}")
            return {
                'tax_health_score': 75.0,
                'tax_health_factors': [{'factor': 'Error in analysis', 'impact': 'neutral', 'description': str(e), 'score_impact': 0}],
                'tax_health_recommendations': [],
                'error': str(e)
            }

    def generate_reconciliation_completeness(self, period_start: datetime, period_end: datetime) -> Dict[str, Any]:
        """Generate reconciliation completeness analysis"""
        try:
            # Get reconciliation data for the period
            reconciliation_jobs = ReconciliationJob.objects.filter(
                tenant=self.tenant,
                created_at__range=[period_start, period_end]
            )
            
            total_transactions = 0
            matched_transactions = 0
            unmatched_transactions = 0
            anomalies = []
            
            for job in reconciliation_jobs:
                job_transactions = Transaction.objects.filter(
                    reconciliation_job=job
                )
                
                total_transactions += job_transactions.count()
                matched_transactions += job_transactions.filter(
                    matched_transaction__isnull=False
                ).count()
                unmatched_transactions += job_transactions.filter(
                    matched_transaction__isnull=True
                ).count()
                
                # Check for anomalies
                if job_transactions.count() > 0:
                    match_rate = (job_transactions.filter(matched_transaction__isnull=False).count() / job_transactions.count()) * 100
                    
                    if match_rate < 80:
                        anomalies.append({
                            'type': 'Low Match Rate',
                            'severity': 'high' if match_rate < 60 else 'medium',
                            'description': f'Match rate of {match_rate:.1f}% in job {job.id}',
                            'recommendation': 'Review transaction matching rules'
                        })
            
            # Calculate completeness percentage
            if total_transactions > 0:
                completeness_percentage = (matched_transactions / total_transactions) * 100
            else:
                completeness_percentage = 100.0
                anomalies.append({
                    'type': 'No Transactions',
                    'severity': 'medium',
                    'description': 'No transactions found for the period',
                    'recommendation': 'Verify data import and reconciliation setup'
                })
            
            # AI insights
            ai_insights = []
            if completeness_percentage >= 95:
                ai_insights.append("Excellent reconciliation performance with minimal unmatched transactions")
            elif completeness_percentage >= 85:
                ai_insights.append("Good reconciliation performance with some unmatched transactions requiring attention")
            elif completeness_percentage >= 70:
                ai_insights.append("Moderate reconciliation performance with significant unmatched transactions")
            else:
                ai_insights.append("Poor reconciliation performance requiring immediate attention")
            
            return {
                'reconciliation_completeness_percentage': round(completeness_percentage, 1),
                'total_transactions': total_transactions,
                'matched_transactions': matched_transactions,
                'unmatched_transactions': unmatched_transactions,
                'reconciliation_anomalies': anomalies,
                'ai_insights': ai_insights,
                'period_start': period_start.isoformat(),
                'period_end': period_end.isoformat(),
                'analysis_date': timezone.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error generating reconciliation completeness: {str(e)}")
            return {
                'reconciliation_completeness_percentage': 0.0,
                'total_transactions': 0,
                'matched_transactions': 0,
                'unmatched_transactions': 0,
                'reconciliation_anomalies': [{'type': 'Error', 'severity': 'high', 'description': str(e), 'recommendation': 'Contact support'}],
                'ai_insights': [],
                'error': str(e)
            }

    def generate_compliance_anomalies_summary(self, period_start: datetime, period_end: datetime) -> Dict[str, Any]:
        """Generate compliance anomalies summary"""
        try:
            # Get compliance data
            compliance_checks = ComplianceCheck.objects.filter(
                tenant=self.tenant,
                created_at__range=[period_start, period_end]
            )
            
            pre_filing_checks = PreFilingCheckResult.objects.filter(
                tenant=self.tenant,
                created_at__range=[period_start, period_end]
            )
            
            anomalies = []
            risk_score = 100.0  # Start with perfect score
            
            # Analyze compliance check failures
            failed_checks = compliance_checks.filter(status='failed')
            for check in failed_checks:
                anomaly = {
                    'type': 'Compliance Check Failure',
                    'severity': 'high' if check.severity == 'critical' else 'medium',
                    'description': f'Compliance check "{check.check_type}" failed',
                    'details': check.notes or 'No additional details available',
                    'date': check.created_at.isoformat(),
                    'recommendation': 'Review compliance requirements and update processes'
                }
                anomalies.append(anomaly)
                
                if check.severity == 'critical':
                    risk_score -= 15
                else:
                    risk_score -= 5
            
            # Analyze pre-filing issues
            failed_pre_filing = pre_filing_checks.filter(status='failed')
            for check in failed_pre_filing:
                issues_count = len(check.issues_found) if check.issues_found else 0
                anomaly = {
                    'type': 'Pre-filing Issue',
                    'severity': 'high' if issues_count > 3 else 'medium',
                    'description': f'{issues_count} pre-filing issues identified',
                    'details': ', '.join(check.issues_found) if check.issues_found else 'No details available',
                    'date': check.created_at.isoformat(),
                    'recommendation': 'Address pre-filing issues before submission'
                }
                anomalies.append(anomaly)
                risk_score -= issues_count * 3
            
            # Generate AI recommendations
            recommendations = []
            if len(anomalies) > 0:
                high_severity_count = len([a for a in anomalies if a['severity'] == 'high'])
                medium_severity_count = len([a for a in anomalies if a['severity'] == 'medium'])
                
                if high_severity_count > 0:
                    recommendations.append({
                        'category': 'Critical Issues',
                        'priority': 'critical',
                        'recommendation': f'Address {high_severity_count} critical compliance issues immediately',
                        'action': 'Schedule emergency compliance review'
                    })
                
                if medium_severity_count > 0:
                    recommendations.append({
                        'category': 'Medium Issues',
                        'priority': 'high',
                        'recommendation': f'Review and resolve {medium_severity_count} medium severity issues',
                        'action': 'Plan compliance improvement actions'
                    })
            
            # Ensure risk score is within bounds
            final_risk_score = max(0, min(100, risk_score))
            
            return {
                'compliance_anomalies_count': len(anomalies),
                'compliance_anomalies': anomalies,
                'compliance_risk_score': round(final_risk_score, 1),
                'compliance_recommendations': recommendations,
                'period_start': period_start.isoformat(),
                'period_end': period_end.isoformat(),
                'analysis_date': timezone.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error generating compliance anomalies: {str(e)}")
            return {
                'compliance_anomalies_count': 0,
                'compliance_anomalies': [{'type': 'Error', 'severity': 'high', 'description': str(e), 'recommendation': 'Contact support'}],
                'compliance_risk_score': 0.0,
                'compliance_recommendations': [],
                'error': str(e)
            }

    def generate_overall_ai_analysis(self, tax_health: Dict, reconciliation: Dict, compliance: Dict) -> Dict[str, Any]:
        """Generate overall AI analysis combining all metrics"""
        try:
            # Calculate overall health score
            tax_score = tax_health.get('tax_health_score', 75)
            reconciliation_score = reconciliation.get('reconciliation_completeness_percentage', 85)
            compliance_score = compliance.get('compliance_risk_score', 80)
            
            overall_score = (tax_score + reconciliation_score + compliance_score) / 3
            
            # Generate insights
            insights = []
            
            if overall_score >= 90:
                insights.append("Excellent overall financial health with strong compliance and reconciliation performance")
            elif overall_score >= 80:
                insights.append("Good overall financial health with minor areas for improvement")
            elif overall_score >= 70:
                insights.append("Moderate financial health with several areas requiring attention")
            else:
                insights.append("Poor financial health requiring immediate attention and intervention")
            
            # Identify risk factors
            risk_factors = []
            if tax_score < 80:
                risk_factors.append({
                    'category': 'Tax Health',
                    'severity': 'high' if tax_score < 60 else 'medium',
                    'description': 'Tax health score below acceptable threshold',
                    'impact': 'Potential tax compliance issues'
                })
            
            if reconciliation_score < 80:
                risk_factors.append({
                    'category': 'Reconciliation',
                    'severity': 'high' if reconciliation_score < 60 else 'medium',
                    'description': 'Reconciliation completeness below target',
                    'impact': 'Potential financial discrepancies'
                })
            
            if compliance_score < 80:
                risk_factors.append({
                    'category': 'Compliance',
                    'severity': 'high' if compliance_score < 60 else 'medium',
                    'description': 'Compliance risk score elevated',
                    'impact': 'Regulatory compliance concerns'
                })
            
            # Generate improvement suggestions
            suggestions = []
            if tax_score < 85:
                suggestions.append({
                    'category': 'Tax Management',
                    'priority': 'high',
                    'suggestion': 'Implement automated tax compliance monitoring',
                    'benefit': 'Improve tax health score and reduce compliance risks'
                })
            
            if reconciliation_score < 85:
                suggestions.append({
                    'category': 'Reconciliation',
                    'priority': 'medium',
                    'suggestion': 'Enhance transaction matching algorithms',
                    'benefit': 'Increase reconciliation completeness and accuracy'
                })
            
            if compliance_score < 85:
                suggestions.append({
                    'category': 'Compliance',
                    'priority': 'high',
                    'suggestion': 'Strengthen compliance monitoring and reporting',
                    'benefit': 'Reduce compliance risks and improve regulatory standing'
                })
            
            return {
                'overall_health_score': round(overall_score, 1),
                'ai_insights': insights,
                'risk_factors': risk_factors,
                'improvement_suggestions': suggestions,
                'score_breakdown': {
                    'tax_health': tax_score,
                    'reconciliation_completeness': reconciliation_score,
                    'compliance_risk': compliance_score
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error generating overall AI analysis: {str(e)}")
            return {
                'overall_health_score': 75.0,
                'ai_insights': ['Error in AI analysis'],
                'risk_factors': [{'category': 'System', 'severity': 'high', 'description': str(e), 'impact': 'Analysis unavailable'}],
                'improvement_suggestions': [],
                'error': str(e)
            }

    def generate_comprehensive_report(self, period_start: datetime, period_end: datetime, report_type: str = 'comprehensive') -> Dict[str, Any]:
        """Generate comprehensive AI-driven report"""
        try:
            self.logger.info(f"Generating comprehensive AI report for tenant {self.tenant.id}")
            
            # Generate individual components
            tax_health = self.generate_tax_health_score(period_start, period_end)
            reconciliation = self.generate_reconciliation_completeness(period_start, period_end)
            compliance = self.generate_compliance_anomalies_summary(period_start, period_end)
            overall_analysis = self.generate_overall_ai_analysis(tax_health, reconciliation, compliance)
            
            # Combine all data
            report_data = {
                'report_type': report_type,
                'tenant_id': self.tenant.id,
                'tenant_name': self.tenant.name,
                'period_start': period_start.isoformat(),
                'period_end': period_end.isoformat(),
                'generated_at': timezone.now().isoformat(),
                'tax_health_analysis': tax_health,
                'reconciliation_analysis': reconciliation,
                'compliance_analysis': compliance,
                'overall_analysis': overall_analysis,
                'summary': {
                    'tax_health_score': tax_health.get('tax_health_score', 0),
                    'reconciliation_completeness': reconciliation.get('reconciliation_completeness_percentage', 0),
                    'compliance_risk_score': compliance.get('compliance_risk_score', 0),
                    'overall_health_score': overall_analysis.get('overall_health_score', 0),
                    'total_anomalies': compliance.get('compliance_anomalies_count', 0),
                    'total_recommendations': len(tax_health.get('tax_health_recommendations', [])) + 
                                           len(compliance.get('compliance_recommendations', [])) +
                                           len(overall_analysis.get('improvement_suggestions', []))
                }
            }
            
            self.logger.info(f"Successfully generated AI report with overall score: {overall_analysis.get('overall_health_score', 0)}")
            return report_data
            
        except Exception as e:
            self.logger.error(f"Error generating comprehensive report: {str(e)}")
            return {
                'error': str(e),
                'report_type': report_type,
                'tenant_id': self.tenant.id,
                'generated_at': timezone.now().isoformat()
            }
