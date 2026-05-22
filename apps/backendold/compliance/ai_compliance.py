"""
AI Compliance Checker

AI-powered compliance checking and validation for tax reports and filings.
"""

import json
from datetime import date, datetime
from decimal import Decimal
from typing import Dict, List, Any, Optional
from django.utils import timezone
from .models import TaxJurisdiction, TaxRule, TaxReport, ComplianceCheck
from .tax_engine import TaxCalculationEngine


class AIComplianceChecker:
    """
    AI-powered compliance checker for tax reports and filings
    """
    
    def __init__(self, jurisdiction: TaxJurisdiction):
        self.jurisdiction = jurisdiction
        self.tax_engine = TaxCalculationEngine(jurisdiction)
    
    def check_vat_compliance(self, report_data: Dict[str, Any], 
                           transactions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Check VAT compliance using AI analysis
        """
        issues = []
        recommendations = []
        compliance_score = 100.0
        
        # Check VAT rate consistency
        vat_rate_issues = self._check_vat_rates(transactions)
        if vat_rate_issues:
            issues.extend(vat_rate_issues)
            compliance_score -= len(vat_rate_issues) * 5
        
        # Check input/output VAT balance
        balance_issues = self._check_vat_balance(report_data, transactions)
        if balance_issues:
            issues.extend(balance_issues)
            compliance_score -= len(balance_issues) * 10
        
        # Check exemption certificates
        exemption_issues = self._check_exemption_certificates(transactions)
        if exemption_issues:
            issues.extend(exemption_issues)
            compliance_score -= len(exemption_issues) * 3
        
        # Check filing deadlines
        deadline_issues = self._check_filing_deadlines(report_data)
        if deadline_issues:
            issues.extend(deadline_issues)
            compliance_score -= len(deadline_issues) * 8
        
        # Generate recommendations
        recommendations = self._generate_vat_recommendations(issues, transactions)
        
        return {
            'compliance_score': max(0, compliance_score),
            'issues_found': issues,
            'recommendations': recommendations,
            'check_type': 'vat_compliance',
            'jurisdiction': self.jurisdiction.name,
            'checked_at': timezone.now().isoformat()
        }
    
    def check_gst_compliance(self, report_data: Dict[str, Any], 
                           transactions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Check GST compliance using AI analysis
        """
        issues = []
        recommendations = []
        compliance_score = 100.0
        
        # Check GST rate consistency
        gst_rate_issues = self._check_gst_rates(transactions)
        if gst_rate_issues:
            issues.extend(gst_rate_issues)
            compliance_score -= len(gst_rate_issues) * 5
        
        # Check input tax credits
        itc_issues = self._check_input_tax_credits(report_data, transactions)
        if itc_issues:
            issues.extend(itc_issues)
            compliance_score -= len(itc_issues) * 8
        
        # Check reverse charge mechanism
        rcm_issues = self._check_reverse_charge_mechanism(transactions)
        if rcm_issues:
            issues.extend(rcm_issues)
            compliance_score -= len(rcm_issues) * 6
        
        # Check HSN/SAC codes
        hsn_issues = self._check_hsn_sac_codes(transactions)
        if hsn_issues:
            issues.extend(hsn_issues)
            compliance_score -= len(hsn_issues) * 4
        
        # Generate recommendations
        recommendations = self._generate_gst_recommendations(issues, transactions)
        
        return {
            'compliance_score': max(0, compliance_score),
            'issues_found': issues,
            'recommendations': recommendations,
            'check_type': 'gst_compliance',
            'jurisdiction': self.jurisdiction.name,
            'checked_at': timezone.now().isoformat()
        }
    
    def check_income_tax_compliance(self, report_data: Dict[str, Any], 
                                  transactions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Check income tax compliance using AI analysis
        """
        issues = []
        recommendations = []
        compliance_score = 100.0
        
        # Check tax bracket calculations
        bracket_issues = self._check_tax_brackets(transactions)
        if bracket_issues:
            issues.extend(bracket_issues)
            compliance_score -= len(bracket_issues) * 7
        
        # Check deductions and exemptions
        deduction_issues = self._check_deductions_exemptions(report_data, transactions)
        if deduction_issues:
            issues.extend(deduction_issues)
            compliance_score -= len(deduction_issues) * 6
        
        # Check TDS compliance
        tds_issues = self._check_tds_compliance(transactions)
        if tds_issues:
            issues.extend(tds_issues)
            compliance_score -= len(tds_issues) * 8
        
        # Check advance tax payments
        advance_tax_issues = self._check_advance_tax_payments(report_data, transactions)
        if advance_tax_issues:
            issues.extend(advance_tax_issues)
            compliance_score -= len(advance_tax_issues) * 5
        
        # Generate recommendations
        recommendations = self._generate_income_tax_recommendations(issues, transactions)
        
        return {
            'compliance_score': max(0, compliance_score),
            'issues_found': issues,
            'recommendations': recommendations,
            'check_type': 'income_tax_compliance',
            'jurisdiction': self.jurisdiction.name,
            'checked_at': timezone.now().isoformat()
        }
    
    def check_payroll_tax_compliance(self, report_data: Dict[str, Any], 
                                   payroll_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Check payroll tax compliance using AI analysis
        """
        issues = []
        recommendations = []
        compliance_score = 100.0
        
        # Check employee tax calculations
        employee_tax_issues = self._check_employee_tax_calculations(payroll_data)
        if employee_tax_issues:
            issues.extend(employee_tax_issues)
            compliance_score -= len(employee_tax_issues) * 6
        
        # Check employer contributions
        employer_contribution_issues = self._check_employer_contributions(payroll_data)
        if employer_contribution_issues:
            issues.extend(employer_contribution_issues)
            compliance_score -= len(employer_contribution_issues) * 5
        
        # Check statutory deductions
        statutory_issues = self._check_statutory_deductions(payroll_data)
        if statutory_issues:
            issues.extend(statutory_issues)
            compliance_score -= len(statutory_issues) * 7
        
        # Check filing deadlines
        filing_issues = self._check_payroll_filing_deadlines(report_data)
        if filing_issues:
            issues.extend(filing_issues)
            compliance_score -= len(filing_issues) * 8
        
        # Generate recommendations
        recommendations = self._generate_payroll_recommendations(issues, payroll_data)
        
        return {
            'compliance_score': max(0, compliance_score),
            'issues_found': issues,
            'recommendations': recommendations,
            'check_type': 'payroll_tax_compliance',
            'jurisdiction': self.jurisdiction.name,
            'checked_at': timezone.now().isoformat()
        }
    
    def _check_vat_rates(self, transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Check VAT rate consistency"""
        issues = []
        
        # Get standard VAT rates from jurisdiction
        standard_rates = self.jurisdiction.tax_rates.get('vat', {}).get('standard_rates', [])
        
        for transaction in transactions:
            vat_rate = transaction.get('vat_rate')
            if vat_rate is None:
                continue
            
            # Check if rate is valid
            if vat_rate not in standard_rates:
                issues.append({
                    'type': 'invalid_vat_rate',
                    'severity': 'high',
                    'transaction_id': transaction.get('id'),
                    'message': f'VAT rate {vat_rate}% is not a standard rate for {self.jurisdiction.name}',
                    'suggested_rate': standard_rates[0] if standard_rates else None
                })
        
        return issues
    
    def _check_vat_balance(self, report_data: Dict[str, Any], 
                          transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Check input/output VAT balance"""
        issues = []
        
        input_vat = Decimal(str(report_data.get('input_vat', 0)))
        output_vat = Decimal(str(report_data.get('output_vat', 0)))
        
        # Calculate expected balance
        expected_balance = output_vat - input_vat
        actual_balance = Decimal(str(report_data.get('vat_payable', 0)))
        
        # Check for significant differences
        difference = abs(expected_balance - actual_balance)
        if difference > Decimal('0.01'):  # More than 1 cent difference
            issues.append({
                'type': 'vat_balance_mismatch',
                'severity': 'high',
                'message': f'VAT balance mismatch: expected {expected_balance}, actual {actual_balance}',
                'difference': float(difference),
                'expected_balance': float(expected_balance),
                'actual_balance': float(actual_balance)
            })
        
        return issues
    
    def _check_exemption_certificates(self, transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Check exemption certificates for zero-rated transactions"""
        issues = []
        
        for transaction in transactions:
            if transaction.get('vat_rate') == 0 and not transaction.get('exemption_certificate'):
                issues.append({
                    'type': 'missing_exemption_certificate',
                    'severity': 'medium',
                    'transaction_id': transaction.get('id'),
                    'message': 'Zero-rated transaction without exemption certificate',
                    'amount': float(transaction.get('amount', 0))
                })
        
        return issues
    
    def _check_filing_deadlines(self, report_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check filing deadlines"""
        issues = []
        
        due_date = report_data.get('due_date')
        if due_date:
            due_date = datetime.strptime(due_date, '%Y-%m-%d').date()
            if due_date < date.today():
                days_overdue = (date.today() - due_date).days
                issues.append({
                    'type': 'filing_deadline_overdue',
                    'severity': 'high',
                    'message': f'Filing deadline overdue by {days_overdue} days',
                    'due_date': due_date.isoformat(),
                    'days_overdue': days_overdue
                })
        
        return issues
    
    def _check_gst_rates(self, transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Check GST rate consistency"""
        issues = []
        
        # Get standard GST rates from jurisdiction
        standard_rates = self.jurisdiction.tax_rates.get('gst', {}).get('standard_rates', [])
        
        for transaction in transactions:
            gst_rate = transaction.get('gst_rate')
            if gst_rate is None:
                continue
            
            if gst_rate not in standard_rates:
                issues.append({
                    'type': 'invalid_gst_rate',
                    'severity': 'high',
                    'transaction_id': transaction.get('id'),
                    'message': f'GST rate {gst_rate}% is not a standard rate for {self.jurisdiction.name}',
                    'suggested_rate': standard_rates[0] if standard_rates else None
                })
        
        return issues
    
    def _check_input_tax_credits(self, report_data: Dict[str, Any], 
                               transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Check input tax credit calculations"""
        issues = []
        
        # Calculate expected ITC
        expected_itc = Decimal('0.00')
        for transaction in transactions:
            if transaction.get('is_input_supply', False):
                gst_amount = transaction.get('gst_amount', 0)
                expected_itc += Decimal(str(gst_amount))
        
        actual_itc = Decimal(str(report_data.get('input_tax_credit', 0)))
        
        difference = abs(expected_itc - actual_itc)
        if difference > Decimal('0.01'):
            issues.append({
                'type': 'itc_calculation_error',
                'severity': 'high',
                'message': f'Input tax credit mismatch: expected {expected_itc}, actual {actual_itc}',
                'difference': float(difference)
            })
        
        return issues
    
    def _check_reverse_charge_mechanism(self, transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Check reverse charge mechanism compliance"""
        issues = []
        
        for transaction in transactions:
            if transaction.get('is_reverse_charge', False):
                # Check if reverse charge is properly applied
                if not transaction.get('reverse_charge_gst'):
                    issues.append({
                        'type': 'missing_reverse_charge_gst',
                        'severity': 'high',
                        'transaction_id': transaction.get('id'),
                        'message': 'Reverse charge transaction without GST calculation'
                    })
        
        return issues
    
    def _check_hsn_sac_codes(self, transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Check HSN/SAC code validity"""
        issues = []
        
        for transaction in transactions:
            hsn_code = transaction.get('hsn_code')
            if hsn_code and len(hsn_code) < 4:
                issues.append({
                    'type': 'invalid_hsn_code',
                    'severity': 'medium',
                    'transaction_id': transaction.get('id'),
                    'message': f'Invalid HSN/SAC code: {hsn_code}',
                    'hsn_code': hsn_code
                })
        
        return issues
    
    def _check_tax_brackets(self, transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Check tax bracket calculations"""
        issues = []
        
        for transaction in transactions:
            income = Decimal(str(transaction.get('income', 0)))
            tax_calculated = Decimal(str(transaction.get('tax_calculated', 0)))
            
            # Use tax engine to calculate expected tax
            tax_result = self.tax_engine.calculate_tax('income', income, {
                'entity_type': transaction.get('entity_type', 'individual')
            })
            
            expected_tax = tax_result['tax_amount']
            difference = abs(tax_calculated - expected_tax)
            
            if difference > Decimal('0.01'):
                issues.append({
                    'type': 'tax_bracket_error',
                    'severity': 'high',
                    'transaction_id': transaction.get('id'),
                    'message': f'Tax calculation error: expected {expected_tax}, actual {tax_calculated}',
                    'difference': float(difference)
                })
        
        return issues
    
    def _check_deductions_exemptions(self, report_data: Dict[str, Any], 
                                   transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Check deductions and exemptions"""
        issues = []
        
        # Check for common deduction limits
        total_deductions = Decimal(str(report_data.get('total_deductions', 0)))
        income = Decimal(str(report_data.get('total_income', 0)))
        
        # Check if deductions exceed income
        if total_deductions > income:
            issues.append({
                'type': 'excessive_deductions',
                'severity': 'high',
                'message': f'Total deductions ({total_deductions}) exceed total income ({income})',
                'total_deductions': float(total_deductions),
                'total_income': float(income)
            })
        
        return issues
    
    def _check_tds_compliance(self, transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Check TDS compliance"""
        issues = []
        
        for transaction in transactions:
            if transaction.get('is_tds_applicable', False):
                tds_deducted = Decimal(str(transaction.get('tds_deducted', 0)))
                tds_rate = Decimal(str(transaction.get('tds_rate', 0)))
                amount = Decimal(str(transaction.get('amount', 0)))
                
                expected_tds = amount * tds_rate / 100
                difference = abs(tds_deducted - expected_tds)
                
                if difference > Decimal('0.01'):
                    issues.append({
                        'type': 'tds_calculation_error',
                        'severity': 'high',
                        'transaction_id': transaction.get('id'),
                        'message': f'TDS calculation error: expected {expected_tds}, actual {tds_deducted}',
                        'difference': float(difference)
                    })
        
        return issues
    
    def _check_advance_tax_payments(self, report_data: Dict[str, Any], 
                                  transactions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Check advance tax payments"""
        issues = []
        
        total_advance_tax = Decimal(str(report_data.get('advance_tax_paid', 0)))
        total_tax_liability = Decimal(str(report_data.get('total_tax_liability', 0)))
        
        # Check if advance tax is reasonable (should be at least 90% of liability)
        if total_tax_liability > 0:
            advance_tax_percentage = (total_advance_tax / total_tax_liability) * 100
            if advance_tax_percentage < 90:
                issues.append({
                    'type': 'insufficient_advance_tax',
                    'severity': 'medium',
                    'message': f'Advance tax payment ({advance_tax_percentage:.1f}%) is below 90% of total liability',
                    'advance_tax_percentage': float(advance_tax_percentage)
                })
        
        return issues
    
    def _check_employee_tax_calculations(self, payroll_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Check employee tax calculations"""
        issues = []
        
        for employee in payroll_data:
            gross_salary = Decimal(str(employee.get('gross_salary', 0)))
            tax_deducted = Decimal(str(employee.get('tax_deducted', 0)))
            
            # Calculate expected tax using tax engine
            tax_result = self.tax_engine.calculate_tax('payroll', gross_salary, {
                'employee_type': employee.get('employee_type', 'regular')
            })
            
            expected_tax = tax_result['tax_amount']
            difference = abs(tax_deducted - expected_tax)
            
            if difference > Decimal('0.01'):
                issues.append({
                    'type': 'employee_tax_error',
                    'severity': 'high',
                    'employee_id': employee.get('employee_id'),
                    'message': f'Employee tax calculation error: expected {expected_tax}, actual {tax_deducted}',
                    'difference': float(difference)
                })
        
        return issues
    
    def _check_employer_contributions(self, payroll_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Check employer contributions"""
        issues = []
        
        for employee in payroll_data:
            gross_salary = Decimal(str(employee.get('gross_salary', 0)))
            employer_contribution = Decimal(str(employee.get('employer_contribution', 0)))
            
            # Check if employer contribution is reasonable (typically 12-15% of gross)
            expected_contribution = gross_salary * Decimal('0.12')  # 12%
            difference = abs(employer_contribution - expected_contribution)
            
            if difference > gross_salary * Decimal('0.05'):  # More than 5% difference
                issues.append({
                    'type': 'employer_contribution_error',
                    'severity': 'medium',
                    'employee_id': employee.get('employee_id'),
                    'message': f'Employer contribution seems incorrect: {employer_contribution}',
                    'expected_range': f'{expected_contribution * 0.8} - {expected_contribution * 1.2}'
                })
        
        return issues
    
    def _check_statutory_deductions(self, payroll_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Check statutory deductions"""
        issues = []
        
        for employee in payroll_data:
            gross_salary = Decimal(str(employee.get('gross_salary', 0)))
            statutory_deductions = Decimal(str(employee.get('statutory_deductions', 0)))
            
            # Check if statutory deductions are reasonable
            if statutory_deductions > gross_salary * Decimal('0.3'):  # More than 30% of gross
                issues.append({
                    'type': 'excessive_statutory_deductions',
                    'severity': 'medium',
                    'employee_id': employee.get('employee_id'),
                    'message': f'Statutory deductions ({statutory_deductions}) seem excessive for gross salary ({gross_salary})',
                    'percentage': float((statutory_deductions / gross_salary) * 100)
                })
        
        return issues
    
    def _check_payroll_filing_deadlines(self, report_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check payroll filing deadlines"""
        issues = []
        
        due_date = report_data.get('due_date')
        if due_date:
            due_date = datetime.strptime(due_date, '%Y-%m-%d').date()
            if due_date < date.today():
                days_overdue = (date.today() - due_date).days
                issues.append({
                    'type': 'payroll_filing_overdue',
                    'severity': 'high',
                    'message': f'Payroll filing deadline overdue by {days_overdue} days',
                    'due_date': due_date.isoformat(),
                    'days_overdue': days_overdue
                })
        
        return issues
    
    def _generate_vat_recommendations(self, issues: List[Dict[str, Any]], 
                                    transactions: List[Dict[str, Any]]) -> List[str]:
        """Generate VAT-specific recommendations"""
        recommendations = []
        
        if any(issue['type'] == 'invalid_vat_rate' for issue in issues):
            recommendations.append("Review and update VAT rates to match current jurisdiction standards")
        
        if any(issue['type'] == 'vat_balance_mismatch' for issue in issues):
            recommendations.append("Reconcile input and output VAT calculations")
        
        if any(issue['type'] == 'missing_exemption_certificate' for issue in issues):
            recommendations.append("Obtain and attach exemption certificates for zero-rated transactions")
        
        return recommendations
    
    def _generate_gst_recommendations(self, issues: List[Dict[str, Any]], 
                                    transactions: List[Dict[str, Any]]) -> List[str]:
        """Generate GST-specific recommendations"""
        recommendations = []
        
        if any(issue['type'] == 'invalid_gst_rate' for issue in issues):
            recommendations.append("Update GST rates to match current tax slabs")
        
        if any(issue['type'] == 'itc_calculation_error' for issue in issues):
            recommendations.append("Review input tax credit calculations and supporting documents")
        
        if any(issue['type'] == 'missing_reverse_charge_gst' for issue in issues):
            recommendations.append("Apply reverse charge mechanism correctly for applicable transactions")
        
        return recommendations
    
    def _generate_income_tax_recommendations(self, issues: List[Dict[str, Any]], 
                                           transactions: List[Dict[str, Any]]) -> List[str]:
        """Generate income tax-specific recommendations"""
        recommendations = []
        
        if any(issue['type'] == 'tax_bracket_error' for issue in issues):
            recommendations.append("Review tax bracket calculations and ensure correct rates are applied")
        
        if any(issue['type'] == 'excessive_deductions' for issue in issues):
            recommendations.append("Verify deduction claims and ensure they don't exceed income")
        
        if any(issue['type'] == 'tds_calculation_error' for issue in issues):
            recommendations.append("Review TDS calculations and ensure correct rates are applied")
        
        return recommendations
    
    def _generate_payroll_recommendations(self, issues: List[Dict[str, Any]], 
                                        payroll_data: List[Dict[str, Any]]) -> List[str]:
        """Generate payroll-specific recommendations"""
        recommendations = []
        
        if any(issue['type'] == 'employee_tax_error' for issue in issues):
            recommendations.append("Review employee tax calculations and ensure correct tax brackets")
        
        if any(issue['type'] == 'employer_contribution_error' for issue in issues):
            recommendations.append("Verify employer contribution calculations")
        
        if any(issue['type'] == 'excessive_statutory_deductions' for issue in issues):
            recommendations.append("Review statutory deduction calculations")
        
        return recommendations
