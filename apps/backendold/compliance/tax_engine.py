"""
Tax Calculation Engine

Configurable tax calculation engine for different jurisdictions and tax types.
"""

from decimal import Decimal, ROUND_HALF_UP
from datetime import date, datetime
from typing import Dict, List, Any, Optional
from django.utils import timezone
from .models import TaxJurisdiction, TaxRule, TaxReport, TaxCalculation


class TaxCalculationEngine:
    """
    Tax calculation engine that applies configurable rules
    """
    
    def __init__(self, jurisdiction: TaxJurisdiction):
        self.jurisdiction = jurisdiction
        self.rules = self._load_active_rules()
    
    def _load_active_rules(self) -> List[TaxRule]:
        """Load active tax rules for the jurisdiction"""
        current_date = timezone.now().date()
        
        return TaxRule.objects.filter(
            jurisdiction=self.jurisdiction,
            is_active=True,
            effective_date__lte=current_date
        ).filter(
            Q(expiry_date__isnull=True) | Q(expiry_date__gte=current_date)
        ).order_by('priority', 'name')
    
    def calculate_tax(self, tax_type: str, base_amount: Decimal, 
                     context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Calculate tax for a given tax type and base amount
        """
        if context is None:
            context = {}
        
        # Get applicable rules for the tax type
        applicable_rules = [
            rule for rule in self.rules 
            if rule.tax_type == tax_type and self._rule_applies(rule, context)
        ]
        
        if not applicable_rules:
            return {
                'tax_amount': Decimal('0.00'),
                'applied_rules': [],
                'calculations': [],
                'warnings': ['No applicable tax rules found']
            }
        
        # Apply rules in priority order
        total_tax = Decimal('0.00')
        applied_rules = []
        calculations = []
        warnings = []
        
        for rule in applicable_rules:
            try:
                calculation_result = self._apply_rule(rule, base_amount, context)
                
                if calculation_result['tax_amount'] > 0:
                    total_tax += calculation_result['tax_amount']
                    applied_rules.append(rule)
                    calculations.append(calculation_result)
                    
                    if calculation_result.get('warning'):
                        warnings.append(calculation_result['warning'])
                        
            except Exception as e:
                warnings.append(f"Error applying rule {rule.name}: {str(e)}")
        
        return {
            'tax_amount': total_tax.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            'applied_rules': [self._rule_to_dict(rule) for rule in applied_rules],
            'calculations': calculations,
            'warnings': warnings,
            'jurisdiction': self.jurisdiction.name,
            'currency': self.jurisdiction.currency
        }
    
    def _rule_applies(self, rule: TaxRule, context: Dict[str, Any]) -> bool:
        """Check if a rule applies to the given context"""
        conditions = rule.conditions
        
        if not conditions:
            return True
        
        # Check entity type conditions
        if 'entity_types' in conditions:
            entity_type = context.get('entity_type')
            if entity_type not in conditions['entity_types']:
                return False
        
        # Check amount thresholds
        if 'min_amount' in conditions:
            base_amount = context.get('base_amount', Decimal('0'))
            if base_amount < Decimal(str(conditions['min_amount'])):
                return False
        
        if 'max_amount' in conditions:
            base_amount = context.get('base_amount', Decimal('0'))
            if base_amount > Decimal(str(conditions['max_amount'])):
                return False
        
        # Check date conditions
        if 'effective_from' in conditions:
            effective_date = datetime.strptime(conditions['effective_from'], '%Y-%m-%d').date()
            if context.get('transaction_date', date.today()) < effective_date:
                return False
        
        if 'effective_until' in conditions:
            effective_date = datetime.strptime(conditions['effective_until'], '%Y-%m-%d').date()
            if context.get('transaction_date', date.today()) > effective_date:
                return False
        
        # Check custom conditions
        if 'custom_conditions' in conditions:
            for condition in conditions['custom_conditions']:
                if not self._evaluate_custom_condition(condition, context):
                    return False
        
        return True
    
    def _apply_rule(self, rule: TaxRule, base_amount: Decimal, 
                   context: Dict[str, Any]) -> Dict[str, Any]:
        """Apply a specific tax rule"""
        rule_type = rule.rule_type
        calculation_logic = rule.calculation_logic
        parameters = rule.parameters
        
        if rule_type == 'rate':
            return self._apply_rate_rule(rule, base_amount, context)
        elif rule_type == 'threshold':
            return self._apply_threshold_rule(rule, base_amount, context)
        elif rule_type == 'exemption':
            return self._apply_exemption_rule(rule, base_amount, context)
        elif rule_type == 'deduction':
            return self._apply_deduction_rule(rule, base_amount, context)
        elif rule_type == 'calculation':
            return self._apply_calculation_rule(rule, base_amount, context)
        elif rule_type == 'validation':
            return self._apply_validation_rule(rule, base_amount, context)
        else:
            return {
                'tax_amount': Decimal('0.00'),
                'rule_name': rule.name,
                'rule_type': rule_type,
                'warning': f'Unknown rule type: {rule_type}'
            }
    
    def _apply_rate_rule(self, rule: TaxRule, base_amount: Decimal, 
                        context: Dict[str, Any]) -> Dict[str, Any]:
        """Apply a tax rate rule"""
        parameters = rule.parameters
        rate = Decimal(str(parameters.get('rate', 0)))
        
        # Check for progressive rates
        if 'brackets' in parameters:
            return self._apply_progressive_rates(rule, base_amount, context)
        
        # Simple flat rate
        tax_amount = base_amount * rate / 100
        
        return {
            'tax_amount': tax_amount,
            'rule_name': rule.name,
            'rule_type': 'rate',
            'rate': float(rate),
            'base_amount': float(base_amount),
            'calculation': f"{base_amount} * {rate}% = {tax_amount}"
        }
    
    def _apply_progressive_rates(self, rule: TaxRule, base_amount: Decimal, 
                               context: Dict[str, Any]) -> Dict[str, Any]:
        """Apply progressive tax rates"""
        parameters = rule.parameters
        brackets = parameters.get('brackets', [])
        
        total_tax = Decimal('0.00')
        remaining_amount = base_amount
        calculations = []
        
        for bracket in brackets:
            bracket_min = Decimal(str(bracket.get('min', 0)))
            bracket_max = Decimal(str(bracket.get('max', float('inf'))))
            bracket_rate = Decimal(str(bracket.get('rate', 0)))
            
            if remaining_amount <= 0:
                break
            
            # Calculate taxable amount in this bracket
            taxable_in_bracket = min(remaining_amount, bracket_max - bracket_min)
            if taxable_in_bracket > 0:
                tax_in_bracket = taxable_in_bracket * bracket_rate / 100
                total_tax += tax_in_bracket
                remaining_amount -= taxable_in_bracket
                
                calculations.append({
                    'bracket': f"{bracket_min} - {bracket_max}",
                    'rate': float(bracket_rate),
                    'taxable_amount': float(taxable_in_bracket),
                    'tax_amount': float(tax_in_bracket)
                })
        
        return {
            'tax_amount': total_tax,
            'rule_name': rule.name,
            'rule_type': 'progressive_rate',
            'base_amount': float(base_amount),
            'bracket_calculations': calculations,
            'calculation': f"Progressive calculation: {len(calculations)} brackets"
        }
    
    def _apply_threshold_rule(self, rule: TaxRule, base_amount: Decimal, 
                            context: Dict[str, Any]) -> Dict[str, Any]:
        """Apply a threshold rule"""
        parameters = rule.parameters
        threshold = Decimal(str(parameters.get('threshold', 0)))
        rate = Decimal(str(parameters.get('rate', 0)))
        
        if base_amount <= threshold:
            return {
                'tax_amount': Decimal('0.00'),
                'rule_name': rule.name,
                'rule_type': 'threshold',
                'threshold': float(threshold),
                'base_amount': float(base_amount),
                'calculation': f"Amount {base_amount} below threshold {threshold}"
            }
        
        # Apply rate to amount above threshold
        taxable_amount = base_amount - threshold
        tax_amount = taxable_amount * rate / 100
        
        return {
            'tax_amount': tax_amount,
            'rule_name': rule.name,
            'rule_type': 'threshold',
            'threshold': float(threshold),
            'rate': float(rate),
            'base_amount': float(base_amount),
            'taxable_amount': float(taxable_amount),
            'calculation': f"({base_amount} - {threshold}) * {rate}% = {tax_amount}"
        }
    
    def _apply_exemption_rule(self, rule: TaxRule, base_amount: Decimal, 
                            context: Dict[str, Any]) -> Dict[str, Any]:
        """Apply an exemption rule"""
        parameters = rule.parameters
        exemption_amount = Decimal(str(parameters.get('exemption_amount', 0)))
        
        if base_amount <= exemption_amount:
            return {
                'tax_amount': Decimal('0.00'),
                'rule_name': rule.name,
                'rule_type': 'exemption',
                'exemption_amount': float(exemption_amount),
                'base_amount': float(base_amount),
                'calculation': f"Full exemption: {base_amount} <= {exemption_amount}"
            }
        
        # Partial exemption
        remaining_amount = base_amount - exemption_amount
        return {
            'tax_amount': Decimal('0.00'),
            'rule_name': rule.name,
            'rule_type': 'exemption',
            'exemption_amount': float(exemption_amount),
            'remaining_amount': float(remaining_amount),
            'base_amount': float(base_amount),
            'calculation': f"Partial exemption: {exemption_amount} exempt, {remaining_amount} taxable"
        }
    
    def _apply_deduction_rule(self, rule: TaxRule, base_amount: Decimal, 
                            context: Dict[str, Any]) -> Dict[str, Any]:
        """Apply a deduction rule"""
        parameters = rule.parameters
        deduction_amount = Decimal(str(parameters.get('deduction_amount', 0)))
        deduction_rate = Decimal(str(parameters.get('deduction_rate', 0)))
        
        if deduction_rate > 0:
            deduction_amount = base_amount * deduction_rate / 100
        
        return {
            'tax_amount': Decimal('0.00'),
            'deduction_amount': deduction_amount,
            'rule_name': rule.name,
            'rule_type': 'deduction',
            'base_amount': float(base_amount),
            'calculation': f"Deduction: {deduction_amount}"
        }
    
    def _apply_calculation_rule(self, rule: TaxRule, base_amount: Decimal, 
                              context: Dict[str, Any]) -> Dict[str, Any]:
        """Apply a custom calculation rule"""
        calculation_logic = rule.calculation_logic
        
        if 'formula' in calculation_logic:
            # Evaluate custom formula
            formula = calculation_logic['formula']
            # Replace variables in formula
            for key, value in context.items():
                formula = formula.replace(f"{{{key}}}", str(value))
            
            try:
                # Simple formula evaluation (in production, use a proper expression evaluator)
                tax_amount = eval(formula)
                return {
                    'tax_amount': Decimal(str(tax_amount)),
                    'rule_name': rule.name,
                    'rule_type': 'calculation',
                    'formula': formula,
                    'base_amount': float(base_amount),
                    'calculation': f"Custom formula: {formula} = {tax_amount}"
                }
            except Exception as e:
                return {
                    'tax_amount': Decimal('0.00'),
                    'rule_name': rule.name,
                    'rule_type': 'calculation',
                    'warning': f"Formula evaluation error: {str(e)}"
                }
        
        return {
            'tax_amount': Decimal('0.00'),
            'rule_name': rule.name,
            'rule_type': 'calculation',
            'warning': 'No formula defined in calculation logic'
        }
    
    def _apply_validation_rule(self, rule: TaxRule, base_amount: Decimal, 
                             context: Dict[str, Any]) -> Dict[str, Any]:
        """Apply a validation rule"""
        validation_logic = rule.calculation_logic
        
        if 'max_amount' in validation_logic:
            max_amount = Decimal(str(validation_logic['max_amount']))
            if base_amount > max_amount:
                return {
                    'tax_amount': Decimal('0.00'),
                    'rule_name': rule.name,
                    'rule_type': 'validation',
                    'warning': f"Amount {base_amount} exceeds maximum allowed {max_amount}"
                }
        
        if 'min_amount' in validation_logic:
            min_amount = Decimal(str(validation_logic['min_amount']))
            if base_amount < min_amount:
                return {
                    'tax_amount': Decimal('0.00'),
                    'rule_name': rule.name,
                    'rule_type': 'validation',
                    'warning': f"Amount {base_amount} below minimum required {min_amount}"
                }
        
        return {
            'tax_amount': Decimal('0.00'),
            'rule_name': rule.name,
            'rule_type': 'validation',
            'calculation': 'Validation passed'
        }
    
    def _evaluate_custom_condition(self, condition: Dict[str, Any], 
                                 context: Dict[str, Any]) -> bool:
        """Evaluate a custom condition"""
        condition_type = condition.get('type')
        field = condition.get('field')
        value = condition.get('value')
        context_value = context.get(field)
        
        if condition_type == 'equals':
            return str(context_value) == str(value)
        elif condition_type == 'not_equals':
            return str(context_value) != str(value)
        elif condition_type == 'greater_than':
            return Decimal(str(context_value)) > Decimal(str(value))
        elif condition_type == 'less_than':
            return Decimal(str(context_value)) < Decimal(str(value))
        elif condition_type == 'in':
            return context_value in value
        elif condition_type == 'not_in':
            return context_value not in value
        else:
            return False
    
    def _rule_to_dict(self, rule: TaxRule) -> Dict[str, Any]:
        """Convert rule to dictionary for response"""
        return {
            'id': rule.id,
            'name': rule.name,
            'rule_type': rule.rule_type,
            'tax_type': rule.tax_type,
            'priority': rule.priority,
            'effective_date': rule.effective_date.isoformat(),
            'expiry_date': rule.expiry_date.isoformat() if rule.expiry_date else None
        }
    
    def generate_tax_report(self, report_type: str, reporting_period_start: date,
                          reporting_period_end: date, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate a comprehensive tax report
        """
        report_data = {
            'jurisdiction': self.jurisdiction.name,
            'report_type': report_type,
            'reporting_period': {
                'start': reporting_period_start.isoformat(),
                'end': reporting_period_end.isoformat()
            },
            'currency': self.jurisdiction.currency,
            'calculations': [],
            'summary': {
                'total_transactions': len(data),
                'total_base_amount': Decimal('0.00'),
                'total_tax_amount': Decimal('0.00'),
                'tax_by_type': {}
            }
        }
        
        # Process each transaction
        for transaction in data:
            base_amount = Decimal(str(transaction.get('amount', 0)))
            tax_type = transaction.get('tax_type', 'vat')
            context = transaction.get('context', {})
            
            # Calculate tax
            tax_result = self.calculate_tax(tax_type, base_amount, context)
            
            # Add to summary
            report_data['summary']['total_base_amount'] += base_amount
            report_data['summary']['total_tax_amount'] += tax_result['tax_amount']
            
            if tax_type not in report_data['summary']['tax_by_type']:
                report_data['summary']['tax_by_type'][tax_type] = {
                    'count': 0,
                    'base_amount': Decimal('0.00'),
                    'tax_amount': Decimal('0.00')
                }
            
            report_data['summary']['tax_by_type'][tax_type]['count'] += 1
            report_data['summary']['tax_by_type'][tax_type]['base_amount'] += base_amount
            report_data['summary']['tax_by_type'][tax_type]['tax_amount'] += tax_result['tax_amount']
            
            # Add calculation details
            report_data['calculations'].append({
                'transaction_id': transaction.get('id'),
                'base_amount': float(base_amount),
                'tax_type': tax_type,
                'tax_amount': float(tax_result['tax_amount']),
                'applied_rules': tax_result['applied_rules'],
                'warnings': tax_result['warnings']
            })
        
        return report_data
