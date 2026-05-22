"""
Compliance Utility Functions

Helper functions for compliance operations and data processing.
"""

from datetime import date, datetime
from decimal import Decimal
from typing import Dict, List, Any, Optional
from django.utils import timezone
from django.db.models import Q
from reconciliation.models import Transaction


def get_transaction_data_for_period(tenant, period_start: date, period_end: date, 
                                  data_source: str = 'all') -> List[Dict[str, Any]]:
    """
    Get transaction data for a specific period
    """
    # Build query
    query = Q(tenant=tenant)
    query &= Q(transaction_date__gte=period_start)
    query &= Q(transaction_date__lte=period_end)
    
    # Filter by source if specified
    if data_source != 'all':
        query &= Q(source_system=data_source)
    
    # Get transactions
    transactions = Transaction.objects.filter(query).order_by('transaction_date')
    
    # Convert to list of dictionaries
    transaction_data = []
    for txn in transactions:
        transaction_data.append({
            'id': str(txn.id),
            'transaction_id': txn.transaction_id,
            'transaction_date': txn.transaction_date.isoformat(),
            'amount': float(txn.amount),
            'currency': txn.currency,
            'transaction_type': txn.transaction_type,
            'description': txn.description,
            'reference': txn.reference,
            'category': txn.category,
            'account_number': txn.account_number,
            'account_name': txn.account_name,
            'source_system': txn.source_system,
            'source_data': txn.source_data,
            'is_flagged': txn.is_flagged,
            'flag_reason': txn.flag_reason
        })
    
    return transaction_data


def calculate_tax_summary(transactions: List[Dict[str, Any]], 
                         tax_type: str) -> Dict[str, Any]:
    """
    Calculate tax summary for a list of transactions
    """
    total_amount = Decimal('0.00')
    total_tax = Decimal('0.00')
    transaction_count = len(transactions)
    
    for transaction in transactions:
        amount = Decimal(str(transaction.get('amount', 0)))
        total_amount += amount
        
        # Calculate tax based on transaction data
        tax_amount = calculate_transaction_tax(transaction, tax_type)
        total_tax += tax_amount
    
    return {
        'transaction_count': transaction_count,
        'total_amount': float(total_amount),
        'total_tax': float(total_tax),
        'tax_rate': float((total_tax / total_amount) * 100) if total_amount > 0 else 0.0,
        'currency': transactions[0].get('currency', 'USD') if transactions else 'USD'
    }


def calculate_transaction_tax(transaction: Dict[str, Any], 
                            tax_type: str) -> Decimal:
    """
    Calculate tax for a single transaction
    """
    amount = Decimal(str(transaction.get('amount', 0)))
    
    # Simple tax calculation based on type
    if tax_type == 'vat':
        vat_rate = transaction.get('vat_rate', 20)  # Default 20%
        return amount * Decimal(str(vat_rate)) / 100
    elif tax_type == 'gst':
        gst_rate = transaction.get('gst_rate', 18)  # Default 18%
        return amount * Decimal(str(gst_rate)) / 100
    elif tax_type == 'sales':
        sales_rate = transaction.get('sales_rate', 8)  # Default 8%
        return amount * Decimal(str(sales_rate)) / 100
    else:
        return Decimal('0.00')


def validate_tax_data(data: Dict[str, Any], tax_type: str) -> Dict[str, Any]:
    """
    Validate tax data for completeness and accuracy
    """
    errors = []
    warnings = []
    
    # Check required fields
    required_fields = ['amount', 'transaction_date']
    for field in required_fields:
        if not data.get(field):
            errors.append(f"Missing required field: {field}")
    
    # Validate amount
    try:
        amount = Decimal(str(data.get('amount', 0)))
        if amount <= 0:
            errors.append("Amount must be greater than zero")
    except (ValueError, TypeError):
        errors.append("Invalid amount format")
    
    # Validate date
    try:
        if isinstance(data.get('transaction_date'), str):
            datetime.strptime(data['transaction_date'], '%Y-%m-%d')
    except (ValueError, TypeError):
        errors.append("Invalid date format")
    
    # Tax-specific validations
    if tax_type == 'vat':
        vat_rate = data.get('vat_rate')
        if vat_rate is not None:
            try:
                rate = float(vat_rate)
                if rate < 0 or rate > 100:
                    errors.append("VAT rate must be between 0 and 100")
            except (ValueError, TypeError):
                errors.append("Invalid VAT rate format")
    
    elif tax_type == 'gst':
        gst_rate = data.get('gst_rate')
        if gst_rate is not None:
            try:
                rate = float(gst_rate)
                if rate < 0 or rate > 100:
                    errors.append("GST rate must be between 0 and 100")
            except (ValueError, TypeError):
                errors.append("Invalid GST rate format")
    
    return {
        'is_valid': len(errors) == 0,
        'errors': errors,
        'warnings': warnings
    }


def format_currency(amount: Decimal, currency: str = 'USD') -> str:
    """
    Format currency amount for display
    """
    currency_symbols = {
        'USD': '$',
        'EUR': '€',
        'GBP': '£',
        'JPY': '¥',
        'INR': '₹',
        'CAD': 'C$',
        'AUD': 'A$'
    }
    
    symbol = currency_symbols.get(currency, currency)
    return f"{symbol}{amount:,.2f}"


def calculate_tax_liability(income: Decimal, tax_brackets: List[Dict[str, Any]]) -> Decimal:
    """
    Calculate tax liability using progressive tax brackets
    """
    total_tax = Decimal('0.00')
    remaining_income = income
    
    for bracket in tax_brackets:
        if remaining_income <= 0:
            break
        
        bracket_min = Decimal(str(bracket.get('min', 0)))
        bracket_max = Decimal(str(bracket.get('max', float('inf'))))
        bracket_rate = Decimal(str(bracket.get('rate', 0)))
        
        # Calculate taxable amount in this bracket
        taxable_in_bracket = min(remaining_income, bracket_max - bracket_min)
        if taxable_in_bracket > 0:
            tax_in_bracket = taxable_in_bracket * bracket_rate / 100
            total_tax += tax_in_bracket
            remaining_income -= taxable_in_bracket
    
    return total_tax


def generate_tax_report_summary(report_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate a summary of tax report data
    """
    summary = {
        'total_transactions': report_data.get('summary', {}).get('total_transactions', 0),
        'total_base_amount': report_data.get('summary', {}).get('total_base_amount', 0),
        'total_tax_amount': report_data.get('summary', {}).get('total_tax_amount', 0),
        'tax_by_type': report_data.get('summary', {}).get('tax_by_type', {}),
        'currency': report_data.get('currency', 'USD'),
        'jurisdiction': report_data.get('jurisdiction', ''),
        'report_type': report_data.get('report_type', ''),
        'reporting_period': report_data.get('reporting_period', {}),
        'generated_at': timezone.now().isoformat()
    }
    
    # Calculate additional metrics
    if summary['total_base_amount'] > 0:
        summary['average_tax_rate'] = (summary['total_tax_amount'] / summary['total_base_amount']) * 100
    else:
        summary['average_tax_rate'] = 0.0
    
    return summary


def check_filing_deadlines(jurisdiction_code: str, report_type: str, 
                          reporting_period_end: date) -> Dict[str, Any]:
    """
    Check filing deadlines for a jurisdiction and report type
    """
    # This would typically be loaded from a database or configuration
    # For now, using hardcoded examples
    deadline_rules = {
        'US': {
            'vat_return': 30,  # days after period end
            'income_tax': 90,
            'payroll_tax': 15
        },
        'IN': {
            'gst_return': 20,
            'income_tax': 120,
            'payroll_tax': 7
        },
        'UK': {
            'vat_return': 30,
            'income_tax': 90,
            'payroll_tax': 19
        }
    }
    
    days_to_deadline = deadline_rules.get(jurisdiction_code, {}).get(report_type, 30)
    due_date = reporting_period_end + timezone.timedelta(days=days_to_deadline)
    
    is_overdue = due_date < date.today()
    days_overdue = (date.today() - due_date).days if is_overdue else 0
    
    return {
        'due_date': due_date.isoformat(),
        'is_overdue': is_overdue,
        'days_overdue': days_overdue,
        'days_remaining': (due_date - date.today()).days if not is_overdue else 0
    }


def validate_tax_rates(rates: List[Dict[str, Any]], tax_type: str) -> Dict[str, Any]:
    """
    Validate tax rates for a specific tax type
    """
    errors = []
    warnings = []
    
    if not rates:
        errors.append("No tax rates provided")
        return {'is_valid': False, 'errors': errors, 'warnings': warnings}
    
    for i, rate in enumerate(rates):
        # Check required fields
        if 'rate' not in rate:
            errors.append(f"Rate {i+1}: Missing 'rate' field")
        
        if 'min' not in rate:
            errors.append(f"Rate {i+1}: Missing 'min' field")
        
        # Validate rate value
        try:
            rate_value = float(rate['rate'])
            if rate_value < 0 or rate_value > 100:
                errors.append(f"Rate {i+1}: Rate must be between 0 and 100")
        except (ValueError, TypeError):
            errors.append(f"Rate {i+1}: Invalid rate format")
        
        # Validate min value
        try:
            min_value = float(rate['min'])
            if min_value < 0:
                errors.append(f"Rate {i+1}: Min value must be non-negative")
        except (ValueError, TypeError):
            errors.append(f"Rate {i+1}: Invalid min value format")
        
        # Check for max value
        if 'max' in rate:
            try:
                max_value = float(rate['max'])
                if max_value <= min_value:
                    errors.append(f"Rate {i+1}: Max value must be greater than min value")
            except (ValueError, TypeError):
                errors.append(f"Rate {i+1}: Invalid max value format")
    
    return {
        'is_valid': len(errors) == 0,
        'errors': errors,
        'warnings': warnings
    }


def export_tax_data_to_csv(data: List[Dict[str, Any]], filename: str) -> str:
    """
    Export tax data to CSV format
    """
    import csv
    import os
    from django.conf import settings
    
    # Create directory if it doesn't exist
    export_dir = os.path.join(settings.MEDIA_ROOT, 'exports')
    os.makedirs(export_dir, exist_ok=True)
    
    filepath = os.path.join(export_dir, filename)
    
    if not data:
        return None
    
    # Get field names from first record
    fieldnames = data[0].keys()
    
    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    
    return f"exports/{filename}"


def import_tax_data_from_csv(filepath: str) -> List[Dict[str, Any]]:
    """
    Import tax data from CSV format
    """
    import csv
    
    data = []
    
    try:
        with open(filepath, 'r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                # Convert string values to appropriate types
                if 'amount' in row:
                    try:
                        row['amount'] = float(row['amount'])
                    except (ValueError, TypeError):
                        pass
                
                if 'transaction_date' in row:
                    try:
                        row['transaction_date'] = datetime.strptime(row['transaction_date'], '%Y-%m-%d').date()
                    except (ValueError, TypeError):
                        pass
                
                data.append(row)
    
    except Exception as e:
        print(f"Error importing CSV: {str(e)}")
        return []
    
    return data


def calculate_penalty_amount(tax_amount: Decimal, days_overdue: int, 
                           penalty_rate: float = 0.5) -> Decimal:
    """
    Calculate penalty amount for overdue tax payments
    """
    if days_overdue <= 0:
        return Decimal('0.00')
    
    # Simple penalty calculation: penalty_rate% per month
    months_overdue = days_overdue / 30.0
    penalty_amount = tax_amount * Decimal(str(penalty_rate)) * Decimal(str(months_overdue)) / 100
    
    return penalty_amount


def generate_compliance_report(check_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Generate a comprehensive compliance report
    """
    total_checks = len(check_results)
    passed_checks = sum(1 for result in check_results if result.get('compliance_score', 0) >= 80)
    failed_checks = total_checks - passed_checks
    
    # Calculate overall compliance score
    if total_checks > 0:
        overall_score = sum(result.get('compliance_score', 0) for result in check_results) / total_checks
    else:
        overall_score = 0
    
    # Collect all issues and recommendations
    all_issues = []
    all_recommendations = []
    
    for result in check_results:
        all_issues.extend(result.get('issues_found', []))
        all_recommendations.extend(result.get('recommendations', []))
    
    return {
        'overall_compliance_score': round(overall_score, 2),
        'total_checks': total_checks,
        'passed_checks': passed_checks,
        'failed_checks': failed_checks,
        'total_issues': len(all_issues),
        'total_recommendations': len(all_recommendations),
        'issues_by_severity': {
            'high': len([issue for issue in all_issues if issue.get('severity') == 'high']),
            'medium': len([issue for issue in all_issues if issue.get('severity') == 'medium']),
            'low': len([issue for issue in all_issues if issue.get('severity') == 'low'])
        },
        'check_results': check_results,
        'generated_at': timezone.now().isoformat()
    }
