"""
Tax Rule Engine for Compliance App

This module implements a comprehensive tax rule engine that handles:
- Country-specific tax rules (GST, VAT, SST, IRS, etc.)
- Configurable thresholds and filing deadlines
- Pre-filing compliance checks
- AI-powered tax calculations and validations
"""

import logging
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

from django.db import transaction
from django.utils import timezone
from django.conf import settings

from .models import (
    TaxJurisdiction, TaxRule, TaxCode, TaxRuleEngine,
    PreFilingCheck, PreFilingCheckResult, ComplianceRiskScore
)

logger = logging.getLogger(__name__)


class TaxType(Enum):
    """Tax type enumeration"""
    VAT = "vat"
    GST = "gst"
    SST = "sst"
    INCOME = "income"
    CORPORATE = "corporate"
    PAYROLL = "payroll"
    SALES = "sales"
    PROPERTY = "property"


class RiskLevel(Enum):
    """Risk level enumeration"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class TaxCalculationResult:
    """Result of tax calculation"""
    base_amount: Decimal
    tax_amount: Decimal
    effective_rate: Decimal
    applied_rules: List[str]
    breakdown: Dict[str, Any]
    confidence_score: float


@dataclass
class ComplianceCheckResult:
    """Result of compliance check"""
    check_type: str
    status: str  # passed, failed, warning
    issues_found: List[Dict[str, Any]]
    recommendations: List[str]
    risk_score: float
    severity: RiskLevel


class TaxRuleEngine:
    """
    Main tax rule engine for processing tax calculations and compliance checks
    """
    
    def __init__(self, tenant_id: str, jurisdiction_code: str):
        self.tenant_id = tenant_id
        self.jurisdiction_code = jurisdiction_code
        self.jurisdiction = self._get_jurisdiction()
        self.rule_engine = self._get_rule_engine()
        self.tax_rules = self._load_tax_rules()
        self.tax_codes = self._load_tax_codes()
        
    def _get_jurisdiction(self) -> TaxJurisdiction:
        """Get tax jurisdiction"""
        try:
            return TaxJurisdiction.objects.get(code=self.jurisdiction_code)
        except TaxJurisdiction.DoesNotExist:
            raise ValueError(f"Jurisdiction {self.jurisdiction_code} not found")
    
    def _get_rule_engine(self) -> TaxRuleEngine:
        """Get tax rule engine configuration"""
        try:
            return TaxRuleEngine.objects.get(
                tenant_id=self.tenant_id,
                jurisdiction=self.jurisdiction,
                is_active=True
            )
        except TaxRuleEngine.DoesNotExist:
            # Create default rule engine if not exists
            return self._create_default_rule_engine()
    
    def _create_default_rule_engine(self) -> TaxRuleEngine:
        """Create default rule engine for jurisdiction"""
        from django.contrib.auth import get_user_model
        User = get_user_model()
        
        # Get or create a default user for system operations
        default_user, _ = User.objects.get_or_create(
            username='system',
            defaults={'email': 'system@acurio.com'}
        )
        
        default_config = self._get_default_jurisdiction_config()
        
        return TaxRuleEngine.objects.create(
            name=f"{self.jurisdiction.name} Tax Rule Engine",
            description=f"Default tax rule engine for {self.jurisdiction.name}",
            engine_type='country_specific',
            jurisdiction=self.jurisdiction,
            tax_types=default_config['tax_types'],
            rule_set=default_config['rule_set'],
            thresholds=default_config['thresholds'],
            filing_deadlines=default_config['filing_deadlines'],
            created_by=default_user,
            tenant_id=self.tenant_id
        )
    
    def _get_default_jurisdiction_config(self) -> Dict[str, Any]:
        """Get default configuration for jurisdiction"""
        configs = {
            'US': {
                'tax_types': ['income', 'sales', 'payroll'],
                'rule_set': {
                    'income_tax_brackets': [
                        {'min': 0, 'max': 10275, 'rate': 0.10},
                        {'min': 10275, 'max': 41775, 'rate': 0.12},
                        {'min': 41775, 'max': 89450, 'rate': 0.22},
                        {'min': 89450, 'max': 190750, 'rate': 0.24},
                        {'min': 190750, 'max': 364200, 'rate': 0.32},
                        {'min': 364200, 'max': 462550, 'rate': 0.35},
                        {'min': 462550, 'max': None, 'rate': 0.37}
                    ]
                },
                'thresholds': {
                    'filing_threshold': 12500,
                    'quarterly_estimated_threshold': 1000
                },
                'filing_deadlines': {
                    'income_tax': '2024-04-15',
                    'quarterly_estimated': ['2024-04-15', '2024-06-15', '2024-09-15', '2025-01-15']
                }
            },
            'UK': {
                'tax_types': ['vat', 'income', 'corporate'],
                'rule_set': {
                    'vat_rates': {
                        'standard': 0.20,
                        'reduced': 0.05,
                        'zero': 0.00
                    }
                },
                'thresholds': {
                    'vat_registration': 85000,
                    'vat_deregistration': 83000
                },
                'filing_deadlines': {
                    'vat_return': 'monthly',
                    'corporation_tax': '2024-03-31'
                }
            },
            'AU': {
                'tax_types': ['gst', 'income', 'corporate'],
                'rule_set': {
                    'gst_rate': 0.10
                },
                'thresholds': {
                    'gst_registration': 75000,
                    'gst_deregistration': 75000
                },
                'filing_deadlines': {
                    'gst_return': 'quarterly',
                    'income_tax': '2024-10-31'
                }
            },
            'MY': {
                'tax_types': ['sst', 'income', 'corporate'],
                'rule_set': {
                    'sst_rate': 0.10
                },
                'thresholds': {
                    'sst_registration': 500000
                },
                'filing_deadlines': {
                    'sst_return': 'monthly'
                }
            }
        }
        
        return configs.get(self.jurisdiction_code, {
            'tax_types': ['income', 'sales'],
            'rule_set': {},
            'thresholds': {},
            'filing_deadlines': {}
        })
    
    def _load_tax_rules(self) -> List[TaxRule]:
        """Load active tax rules for jurisdiction"""
        return list(TaxRule.objects.filter(
            jurisdiction=self.jurisdiction,
            is_active=True,
            effective_date__lte=timezone.now().date(),
            tenant_id=self.tenant_id
        ).order_by('priority'))
    
    def _load_tax_codes(self) -> List[TaxCode]:
        """Load active tax codes for jurisdiction"""
        return list(TaxCode.objects.filter(
            jurisdiction=self.jurisdiction,
            is_active=True,
            effective_date__lte=timezone.now().date(),
            tenant_id=self.tenant_id
        ))
    
    def calculate_tax(self, 
                     tax_type: str, 
                     base_amount: Decimal, 
                     context: Dict[str, Any] = None) -> TaxCalculationResult:
        """
        Calculate tax for given amount and context
        
        Args:
            tax_type: Type of tax (vat, gst, income, etc.)
            base_amount: Base amount for calculation
            context: Additional context for calculation
            
        Returns:
            TaxCalculationResult with calculation details
        """
        if context is None:
            context = {}
        
        applied_rules = []
        breakdown = {}
        total_tax = Decimal('0.00')
        
        # Get applicable rules for tax type
        applicable_rules = [
            rule for rule in self.tax_rules 
            if rule.tax_type == tax_type and self._rule_applies(rule, context)
        ]
        
        # Apply rules in priority order
        for rule in sorted(applicable_rules, key=lambda r: r.priority):
            rule_result = self._apply_rule(rule, base_amount, context)
            if rule_result:
                total_tax += rule_result['amount']
                applied_rules.append(rule.name)
                breakdown[rule.name] = rule_result
        
        # Calculate effective rate
        effective_rate = (total_tax / base_amount * 100) if base_amount > 0 else Decimal('0.00')
        
        # Calculate confidence score based on rule coverage
        confidence_score = min(1.0, len(applied_rules) / max(1, len(applicable_rules)))
        
        return TaxCalculationResult(
            base_amount=base_amount,
            tax_amount=total_tax.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            effective_rate=effective_rate.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            applied_rules=applied_rules,
            breakdown=breakdown,
            confidence_score=confidence_score
        )
    
    def _rule_applies(self, rule: TaxRule, context: Dict[str, Any]) -> bool:
        """Check if rule applies to given context"""
        conditions = rule.conditions
        
        # Check amount thresholds
        if 'min_amount' in conditions:
            if context.get('amount', 0) < conditions['min_amount']:
                return False
        
        if 'max_amount' in conditions:
            if context.get('amount', 0) > conditions['max_amount']:
                return False
        
        # Check entity type
        if 'entity_types' in conditions:
            if context.get('entity_type') not in conditions['entity_types']:
                return False
        
        # Check date ranges
        if 'effective_date' in conditions:
            if context.get('transaction_date') < conditions['effective_date']:
                return False
        
        if 'expiry_date' in conditions:
            if context.get('transaction_date') > conditions['expiry_date']:
                return False
        
        return True
    
    def _apply_rule(self, rule: TaxRule, base_amount: Decimal, context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Apply a specific tax rule"""
        calculation_logic = rule.calculation_logic
        parameters = rule.parameters
        
        if rule.rule_type == 'rate':
            rate = parameters.get('rate', 0)
            amount = base_amount * Decimal(str(rate))
            
            return {
                'rule_type': 'rate',
                'rate': rate,
                'amount': amount,
                'description': f"Tax at {rate * 100}% rate"
            }
        
        elif rule.rule_type == 'threshold':
            # Progressive tax calculation
            brackets = calculation_logic.get('brackets', [])
            total_tax = Decimal('0.00')
            
            for bracket in brackets:
                min_amount = Decimal(str(bracket.get('min', 0)))
                max_amount = Decimal(str(bracket.get('max', float('inf'))))
                rate = Decimal(str(bracket.get('rate', 0)))
                
                if base_amount > min_amount:
                    taxable_in_bracket = min(base_amount, max_amount) - min_amount
                    tax_in_bracket = taxable_in_bracket * rate
                    total_tax += tax_in_bracket
            
            return {
                'rule_type': 'threshold',
                'amount': total_tax,
                'description': "Progressive tax calculation"
            }
        
        elif rule.rule_type == 'exemption':
            exemption_amount = parameters.get('exemption_amount', 0)
            if base_amount <= exemption_amount:
                return {
                    'rule_type': 'exemption',
                    'amount': Decimal('0.00'),
                    'description': f"Exempt up to {exemption_amount}"
                }
            else:
                # Apply exemption and calculate on remaining amount
                taxable_amount = base_amount - Decimal(str(exemption_amount))
                rate = parameters.get('rate', 0)
                amount = taxable_amount * Decimal(str(rate))
                
                return {
                    'rule_type': 'exemption',
                    'amount': amount,
                    'description': f"Exemption applied, tax on remaining amount"
                }
        
        return None
    
    def run_pre_filing_checks(self, 
                             tax_period_start: datetime, 
                             tax_period_end: datetime,
                             entity_data: Dict[str, Any]) -> List[ComplianceCheckResult]:
        """
        Run pre-filing compliance checks
        
        Args:
            tax_period_start: Start of tax period
            tax_period_end: End of tax period
            entity_data: Entity data for checks
            
        Returns:
            List of compliance check results
        """
        results = []
        
        # Get active pre-filing checks
        checks = PreFilingCheck.objects.filter(
            rule_engine=self.rule_engine,
            is_active=True,
            tenant_id=self.tenant_id
        ).order_by('priority')
        
        for check in checks:
            try:
                result = self._execute_pre_filing_check(
                    check, tax_period_start, tax_period_end, entity_data
                )
                results.append(result)
                
                # Save result to database
                self._save_check_result(check, result, tax_period_start, tax_period_end, entity_data)
                
            except Exception as e:
                logger.error(f"Error executing pre-filing check {check.name}: {str(e)}")
                results.append(ComplianceCheckResult(
                    check_type=check.check_type,
                    status='error',
                    issues_found=[{'error': str(e)}],
                    recommendations=['Review check configuration'],
                    risk_score=100.0,
                    severity=RiskLevel.CRITICAL
                ))
        
        return results
    
    def _execute_pre_filing_check(self, 
                                 check: PreFilingCheck, 
                                 tax_period_start: datetime,
                                 tax_period_end: datetime,
                                 entity_data: Dict[str, Any]) -> ComplianceCheckResult:
        """Execute a specific pre-filing check"""
        
        if check.check_type == 'missing_invoices':
            return self._check_missing_invoices(check, entity_data)
        
        elif check.check_type == 'tax_code_validation':
            return self._check_tax_code_validation(check, entity_data)
        
        elif check.check_type == 'amount_validation':
            return self._check_amount_validation(check, entity_data)
        
        elif check.check_type == 'threshold_check':
            return self._check_threshold_compliance(check, entity_data)
        
        elif check.check_type == 'deadline_check':
            return self._check_filing_deadlines(check, tax_period_start, tax_period_end)
        
        elif check.check_type == 'consistency_check':
            return self._check_data_consistency(check, entity_data)
        
        elif check.check_type == 'completeness_check':
            return self._check_completeness(check, entity_data)
        
        else:
            return ComplianceCheckResult(
                check_type=check.check_type,
                status='error',
                issues_found=[{'error': 'Unknown check type'}],
                recommendations=[],
                risk_score=50.0,
                severity=RiskLevel.MEDIUM
            )
    
    def _check_missing_invoices(self, check: PreFilingCheck, entity_data: Dict[str, Any]) -> ComplianceCheckResult:
        """Check for missing invoices"""
        issues = []
        recommendations = []
        
        # Get transaction data from entity_data
        transactions = entity_data.get('transactions', [])
        
        # Check for transactions without supporting invoices
        missing_invoices = []
        for transaction in transactions:
            if not transaction.get('invoice_number') and transaction.get('amount', 0) > 100:
                missing_invoices.append({
                    'transaction_id': transaction.get('id'),
                    'amount': transaction.get('amount'),
                    'date': transaction.get('date'),
                    'description': transaction.get('description')
                })
        
        if missing_invoices:
            issues.append({
                'type': 'missing_invoices',
                'count': len(missing_invoices),
                'transactions': missing_invoices[:10],  # Limit for display
                'total_amount': sum(t['amount'] for t in missing_invoices)
            })
            
            recommendations.append("Obtain missing invoices for transactions above threshold")
            recommendations.append("Review invoice collection process")
        
        risk_score = min(100.0, len(missing_invoices) * 10)
        severity = RiskLevel.CRITICAL if len(missing_invoices) > 20 else RiskLevel.HIGH if len(missing_invoices) > 10 else RiskLevel.MEDIUM
        
        return ComplianceCheckResult(
            check_type='missing_invoices',
            status='failed' if missing_invoices else 'passed',
            issues_found=issues,
            recommendations=recommendations,
            risk_score=risk_score,
            severity=severity
        )
    
    def _check_tax_code_validation(self, check: PreFilingCheck, entity_data: Dict[str, Any]) -> ComplianceCheckResult:
        """Check tax code validation and consistency"""
        issues = []
        recommendations = []
        
        transactions = entity_data.get('transactions', [])
        valid_codes = {code.code for code in self.tax_codes}
        
        invalid_codes = []
        inconsistent_codes = []
        
        for transaction in transactions:
            tax_code = transaction.get('tax_code')
            if tax_code and tax_code not in valid_codes:
                invalid_codes.append({
                    'transaction_id': transaction.get('id'),
                    'tax_code': tax_code,
                    'amount': transaction.get('amount')
                })
            
            # Check for inconsistent tax codes with similar transactions
            similar_transactions = [
                t for t in transactions 
                if (t.get('description', '').lower() == transaction.get('description', '').lower() 
                    and t.get('id') != transaction.get('id'))
            ]
            
            if similar_transactions:
                codes = [t.get('tax_code') for t in similar_transactions + [transaction] if t.get('tax_code')]
                if len(set(codes)) > 1:
                    inconsistent_codes.append({
                        'transaction_id': transaction.get('id'),
                        'description': transaction.get('description'),
                        'tax_codes': codes
                    })
        
        if invalid_codes:
            issues.append({
                'type': 'invalid_tax_codes',
                'count': len(invalid_codes),
                'transactions': invalid_codes[:10]
            })
            recommendations.append("Update invalid tax codes to valid ones")
        
        if inconsistent_codes:
            issues.append({
                'type': 'inconsistent_tax_codes',
                'count': len(inconsistent_codes),
                'transactions': inconsistent_codes[:10]
            })
            recommendations.append("Review and standardize tax codes for similar transactions")
        
        total_issues = len(invalid_codes) + len(inconsistent_codes)
        risk_score = min(100.0, total_issues * 5)
        severity = RiskLevel.HIGH if total_issues > 10 else RiskLevel.MEDIUM if total_issues > 5 else RiskLevel.LOW
        
        return ComplianceCheckResult(
            check_type='tax_code_validation',
            status='failed' if total_issues > 0 else 'passed',
            issues_found=issues,
            recommendations=recommendations,
            risk_score=risk_score,
            severity=severity
        )
    
    def _check_amount_validation(self, check: PreFilingCheck, entity_data: Dict[str, Any]) -> ComplianceCheckResult:
        """Check for under-reported amounts and anomalies"""
        issues = []
        recommendations = []
        
        transactions = entity_data.get('transactions', [])
        thresholds = check.threshold_config
        
        under_reported = []
        anomalies = []
        
        for transaction in transactions:
            amount = transaction.get('amount', 0)
            
            # Check for under-reported amounts
            if amount < 0:
                under_reported.append({
                    'transaction_id': transaction.get('id'),
                    'amount': amount,
                    'description': transaction.get('description')
                })
            
            # Check for anomalies (amounts significantly different from similar transactions)
            similar_amounts = [
                t.get('amount', 0) for t in transactions
                if (t.get('description', '').lower() == transaction.get('description', '').lower() 
                    and t.get('id') != transaction.get('id'))
            ]
            
            if similar_amounts:
                avg_amount = sum(similar_amounts) / len(similar_amounts)
                if abs(amount - avg_amount) > avg_amount * 0.5:  # 50% deviation
                    anomalies.append({
                        'transaction_id': transaction.get('id'),
                        'amount': amount,
                        'average_amount': avg_amount,
                        'deviation_percentage': abs(amount - avg_amount) / avg_amount * 100
                    })
        
        if under_reported:
            issues.append({
                'type': 'under_reported_amounts',
                'count': len(under_reported),
                'transactions': under_reported[:10],
                'total_under_reported': sum(t['amount'] for t in under_reported)
            })
            recommendations.append("Review negative amounts for potential errors")
        
        if anomalies:
            issues.append({
                'type': 'amount_anomalies',
                'count': len(anomalies),
                'transactions': anomalies[:10]
            })
            recommendations.append("Review transactions with unusual amounts")
        
        total_issues = len(under_reported) + len(anomalies)
        risk_score = min(100.0, total_issues * 8)
        severity = RiskLevel.HIGH if total_issues > 5 else RiskLevel.MEDIUM if total_issues > 2 else RiskLevel.LOW
        
        return ComplianceCheckResult(
            check_type='amount_validation',
            status='failed' if total_issues > 0 else 'passed',
            issues_found=issues,
            recommendations=recommendations,
            risk_score=risk_score,
            severity=severity
        )
    
    def _check_threshold_compliance(self, check: PreFilingCheck, entity_data: Dict[str, Any]) -> ComplianceCheckResult:
        """Check threshold compliance"""
        issues = []
        recommendations = []
        
        thresholds = check.threshold_config
        total_amount = entity_data.get('total_amount', 0)
        
        for threshold_name, threshold_value in thresholds.items():
            if total_amount > threshold_value:
                issues.append({
                    'type': 'threshold_exceeded',
                    'threshold': threshold_name,
                    'threshold_value': threshold_value,
                    'actual_value': total_amount,
                    'excess': total_amount - threshold_value
                })
                
                recommendations.append(f"Consider additional compliance requirements for {threshold_name}")
        
        risk_score = min(100.0, len(issues) * 20)
        severity = RiskLevel.HIGH if len(issues) > 0 else RiskLevel.LOW
        
        return ComplianceCheckResult(
            check_type='threshold_check',
            status='failed' if issues else 'passed',
            issues_found=issues,
            recommendations=recommendations,
            risk_score=risk_score,
            severity=severity
        )
    
    def _check_filing_deadlines(self, check: PreFilingCheck, tax_period_start: datetime, tax_period_end: datetime) -> ComplianceCheckResult:
        """Check filing deadlines"""
        issues = []
        recommendations = []
        
        filing_deadlines = self.rule_engine.filing_deadlines
        current_date = timezone.now().date()
        
        for tax_type, deadline in filing_deadlines.items():
            if isinstance(deadline, str):
                # Single deadline
                if deadline and current_date > datetime.strptime(deadline, '%Y-%m-%d').date():
                    issues.append({
                        'type': 'deadline_missed',
                        'tax_type': tax_type,
                        'deadline': deadline,
                        'days_overdue': (current_date - datetime.strptime(deadline, '%Y-%m-%d').date()).days
                    })
            elif isinstance(deadline, list):
                # Multiple deadlines (e.g., quarterly)
                for dl in deadline:
                    if dl and current_date > datetime.strptime(dl, '%Y-%m-%d').date():
                        issues.append({
                            'type': 'deadline_missed',
                            'tax_type': tax_type,
                            'deadline': dl,
                            'days_overdue': (current_date - datetime.strptime(dl, '%Y-%m-%d').date()).days
                        })
        
        if issues:
            recommendations.append("File overdue returns immediately")
            recommendations.append("Set up automated filing reminders")
        
        risk_score = min(100.0, len(issues) * 25)
        severity = RiskLevel.CRITICAL if len(issues) > 0 else RiskLevel.LOW
        
        return ComplianceCheckResult(
            check_type='deadline_check',
            status='failed' if issues else 'passed',
            issues_found=issues,
            recommendations=recommendations,
            risk_score=risk_score,
            severity=severity
        )
    
    def _check_data_consistency(self, check: PreFilingCheck, entity_data: Dict[str, Any]) -> ComplianceCheckResult:
        """Check data consistency"""
        issues = []
        recommendations = []
        
        transactions = entity_data.get('transactions', [])
        
        # Check for duplicate transactions
        seen_transactions = {}
        duplicates = []
        
        for transaction in transactions:
            key = f"{transaction.get('amount')}-{transaction.get('date')}-{transaction.get('description')}"
            if key in seen_transactions:
                duplicates.append({
                    'transaction_id': transaction.get('id'),
                    'duplicate_of': seen_transactions[key],
                    'amount': transaction.get('amount')
                })
            else:
                seen_transactions[key] = transaction.get('id')
        
        if duplicates:
            issues.append({
                'type': 'duplicate_transactions',
                'count': len(duplicates),
                'transactions': duplicates[:10]
            })
            recommendations.append("Remove or consolidate duplicate transactions")
        
        # Check for date consistency
        date_issues = []
        for transaction in transactions:
            transaction_date = transaction.get('date')
            if transaction_date:
                # Check if date is in the future
                if isinstance(transaction_date, str):
                    transaction_date = datetime.strptime(transaction_date, '%Y-%m-%d').date()
                
                if transaction_date > timezone.now().date():
                    date_issues.append({
                        'transaction_id': transaction.get('id'),
                        'date': transaction_date,
                        'issue': 'future_date'
                    })
        
        if date_issues:
            issues.append({
                'type': 'date_inconsistencies',
                'count': len(date_issues),
                'transactions': date_issues[:10]
            })
            recommendations.append("Review and correct future-dated transactions")
        
        total_issues = len(duplicates) + len(date_issues)
        risk_score = min(100.0, total_issues * 10)
        severity = RiskLevel.HIGH if total_issues > 5 else RiskLevel.MEDIUM if total_issues > 2 else RiskLevel.LOW
        
        return ComplianceCheckResult(
            check_type='consistency_check',
            status='failed' if total_issues > 0 else 'passed',
            issues_found=issues,
            recommendations=recommendations,
            risk_score=risk_score,
            severity=severity
        )
    
    def _check_completeness(self, check: PreFilingCheck, entity_data: Dict[str, Any]) -> ComplianceCheckResult:
        """Check data completeness"""
        issues = []
        recommendations = []
        
        required_fields = ['id', 'amount', 'date', 'description']
        transactions = entity_data.get('transactions', [])
        
        incomplete_transactions = []
        
        for transaction in transactions:
            missing_fields = []
            for field in required_fields:
                if not transaction.get(field):
                    missing_fields.append(field)
            
            if missing_fields:
                incomplete_transactions.append({
                    'transaction_id': transaction.get('id'),
                    'missing_fields': missing_fields,
                    'completeness_percentage': (len(required_fields) - len(missing_fields)) / len(required_fields) * 100
                })
        
        if incomplete_transactions:
            issues.append({
                'type': 'incomplete_transactions',
                'count': len(incomplete_transactions),
                'transactions': incomplete_transactions[:10],
                'average_completeness': sum(t['completeness_percentage'] for t in incomplete_transactions) / len(incomplete_transactions)
            })
            recommendations.append("Complete missing transaction data")
            recommendations.append("Implement data validation at entry point")
        
        risk_score = min(100.0, len(incomplete_transactions) * 5)
        severity = RiskLevel.HIGH if len(incomplete_transactions) > 10 else RiskLevel.MEDIUM if len(incomplete_transactions) > 5 else RiskLevel.LOW
        
        return ComplianceCheckResult(
            check_type='completeness_check',
            status='failed' if incomplete_transactions else 'passed',
            issues_found=issues,
            recommendations=recommendations,
            risk_score=risk_score,
            severity=severity
        )
    
    def _save_check_result(self, 
                          check: PreFilingCheck, 
                          result: ComplianceCheckResult,
                          tax_period_start: datetime,
                          tax_period_end: datetime,
                          entity_data: Dict[str, Any]):
        """Save check result to database"""
        from django.contrib.auth import get_user_model
        User = get_user_model()
        
        # Get or create a default user for system operations
        default_user, _ = User.objects.get_or_create(
            username='system',
            defaults={'email': 'system@acurio.com'}
        )
        
        PreFilingCheckResult.objects.create(
            pre_filing_check=check,
            status=result.status,
            issues_found=result.issues_found,
            warnings=[],  # Could be populated based on result
            recommendations=result.recommendations,
            tax_period_start=tax_period_start.date(),
            tax_period_end=tax_period_end.date(),
            entity_data=entity_data,
            created_by=default_user,
            tenant_id=self.tenant_id
        )
    
    def generate_risk_score(self, 
                           entity_data: Dict[str, Any],
                           check_results: List[ComplianceCheckResult]) -> ComplianceRiskScore:
        """Generate overall risk score based on check results"""
        
        # Calculate weighted risk score
        total_risk = 0.0
        total_weight = 0.0
        
        severity_weights = {
            RiskLevel.LOW: 1,
            RiskLevel.MEDIUM: 2,
            RiskLevel.HIGH: 3,
            RiskLevel.CRITICAL: 4
        }
        
        for result in check_results:
            weight = severity_weights.get(result.severity, 1)
            total_risk += result.risk_score * weight
            total_weight += weight
        
        overall_risk_score = total_risk / max(total_weight, 1)
        
        # Determine risk level
        if overall_risk_score >= 80:
            risk_level = RiskLevel.CRITICAL
        elif overall_risk_score >= 60:
            risk_level = RiskLevel.HIGH
        elif overall_risk_score >= 40:
            risk_level = RiskLevel.MEDIUM
        else:
            risk_level = RiskLevel.LOW
        
        # Collect risk factors
        risk_factors = []
        for result in check_results:
            if result.issues_found:
                risk_factors.append({
                    'check_type': result.check_type,
                    'severity': result.severity.value,
                    'risk_score': result.risk_score,
                    'issue_count': len(result.issues_found)
                })
        
        # Generate mitigation actions
        mitigation_actions = []
        for result in check_results:
            mitigation_actions.extend(result.recommendations)
        
        from django.contrib.auth import get_user_model
        User = get_user_model()
        
        default_user, _ = User.objects.get_or_create(
            username='system',
            defaults={'email': 'system@acurio.com'}
        )
        
        return ComplianceRiskScore.objects.create(
            entity_id=entity_data.get('entity_id', 'default'),
            risk_category='filing_compliance',
            risk_score=overall_risk_score,
            risk_level=risk_level.value,
            risk_factors=risk_factors,
            mitigation_actions=mitigation_actions,
            assessment_period_start=entity_data.get('period_start', timezone.now().date()),
            assessment_period_end=entity_data.get('period_end', timezone.now().date()),
            assessed_by=default_user,
            tenant_id=self.tenant_id
        )
