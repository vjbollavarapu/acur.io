"""
Reconciliation Utility Functions

Helper functions for data validation, normalization, and processing.
"""

import re
from datetime import datetime, date
from decimal import Decimal, InvalidOperation
from typing import Dict, Any, List, Tuple
import pandas as pd


def validate_transaction_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate transaction data and return validation results
    """
    errors = []
    warnings = []
    
    # Required fields
    required_fields = ['transaction_id', 'transaction_date', 'amount']
    for field in required_fields:
        if not data.get(field):
            errors.append(f"Missing required field: {field}")
    
    # Validate transaction ID
    if data.get('transaction_id'):
        if len(str(data['transaction_id'])) < 3:
            errors.append("Transaction ID must be at least 3 characters")
    
    # Validate date
    if data.get('transaction_date'):
        try:
            if isinstance(data['transaction_date'], str):
                # Try different date formats
                date_formats = ['%Y-%m-%d', '%m/%d/%Y', '%d/%m/%Y', '%Y-%m-%d %H:%M:%S']
                parsed_date = None
                for fmt in date_formats:
                    try:
                        parsed_date = datetime.strptime(data['transaction_date'], fmt).date()
                        break
                    except ValueError:
                        continue
                
                if not parsed_date:
                    errors.append("Invalid date format")
                else:
                    data['transaction_date'] = parsed_date
            elif isinstance(data['transaction_date'], datetime):
                data['transaction_date'] = data['transaction_date'].date()
            elif isinstance(data['transaction_date'], date):
                pass  # Already a date
            else:
                errors.append("Invalid date type")
        except Exception as e:
            errors.append(f"Date validation error: {str(e)}")
    
    # Validate amount
    if data.get('amount'):
        try:
            if isinstance(data['amount'], str):
                # Remove currency symbols and commas
                amount_str = re.sub(r'[^\d.-]', '', data['amount'])
                data['amount'] = Decimal(amount_str)
            elif isinstance(data['amount'], (int, float)):
                data['amount'] = Decimal(str(data['amount']))
            elif isinstance(data['amount'], Decimal):
                pass  # Already a Decimal
            
            # Check for reasonable amount range
            if abs(data['amount']) > Decimal('1000000'):  # 1 million
                warnings.append("Very large amount detected")
            elif abs(data['amount']) < Decimal('0.01'):  # 1 cent
                warnings.append("Very small amount detected")
                
        except (InvalidOperation, ValueError) as e:
            errors.append(f"Invalid amount format: {str(e)}")
    
    # Validate currency
    if data.get('currency'):
        currency = str(data['currency']).upper()
        valid_currencies = ['USD', 'EUR', 'GBP', 'JPY', 'CAD', 'AUD', 'CHF', 'CNY', 'INR']
        if currency not in valid_currencies:
            warnings.append(f"Uncommon currency code: {currency}")
        data['currency'] = currency
    
    # Validate transaction type
    if data.get('transaction_type'):
        valid_types = ['debit', 'credit', 'transfer', 'fee', 'interest']
        if data['transaction_type'].lower() not in valid_types:
            warnings.append(f"Uncommon transaction type: {data['transaction_type']}")
        data['transaction_type'] = data['transaction_type'].lower()
    
    # Validate account number
    if data.get('account_number'):
        account_num = str(data['account_number']).strip()
        if len(account_num) < 4:
            warnings.append("Account number seems too short")
        data['account_number'] = account_num
    
    return {
        'is_valid': len(errors) == 0,
        'errors': errors,
        'warnings': warnings,
        'data': data
    }


def normalize_transaction_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Normalize transaction data to standard format
    """
    normalized = {}
    
    # Normalize transaction ID
    if data.get('transaction_id'):
        normalized['transaction_id'] = str(data['transaction_id']).strip()
    
    # Normalize date
    if data.get('transaction_date'):
        if isinstance(data['transaction_date'], str):
            # Try to parse the date
            date_formats = ['%Y-%m-%d', '%m/%d/%Y', '%d/%m/%Y', '%Y-%m-%d %H:%M:%S']
            for fmt in date_formats:
                try:
                    normalized['transaction_date'] = datetime.strptime(data['transaction_date'], fmt).date()
                    break
                except ValueError:
                    continue
        else:
            normalized['transaction_date'] = data['transaction_date']
    
    # Normalize amount
    if data.get('amount'):
        if isinstance(data['amount'], str):
            # Remove currency symbols and commas
            amount_str = re.sub(r'[^\d.-]', '', data['amount'])
            normalized['amount'] = Decimal(amount_str)
        else:
            normalized['amount'] = Decimal(str(data['amount']))
    
    # Normalize currency
    normalized['currency'] = str(data.get('currency', 'USD')).upper()
    
    # Normalize transaction type
    if data.get('transaction_type'):
        normalized['transaction_type'] = str(data['transaction_type']).lower()
    else:
        # Infer from amount
        if normalized.get('amount', 0) < 0:
            normalized['transaction_type'] = 'debit'
        else:
            normalized['transaction_type'] = 'credit'
    
    # Normalize description
    if data.get('description'):
        normalized['description'] = str(data['description']).strip()
    
    # Normalize reference
    if data.get('reference'):
        normalized['reference'] = str(data['reference']).strip()
    
    # Normalize category
    if data.get('category'):
        normalized['category'] = str(data['category']).strip()
    
    # Normalize account information
    if data.get('account_number'):
        normalized['account_number'] = str(data['account_number']).strip()
    
    if data.get('account_name'):
        normalized['account_name'] = str(data['account_name']).strip()
    
    return normalized


def parse_file_format(file_path: str) -> str:
    """
    Determine file format from file extension
    """
    file_extension = file_path.lower().split('.')[-1]
    
    if file_extension in ['csv']:
        return 'csv'
    elif file_extension in ['xlsx', 'xls']:
        return 'excel'
    elif file_extension in ['json']:
        return 'json'
    else:
        raise ValueError(f"Unsupported file format: {file_extension}")


def generate_field_mapping_template() -> Dict[str, List[str]]:
    """
    Generate a template for field mapping configuration
    """
    return {
        'transaction_id': ['id', 'transaction_id', 'ref', 'reference', 'txn_id'],
        'transaction_date': ['date', 'transaction_date', 'posting_date', 'value_date'],
        'amount': ['amount', 'value', 'sum', 'total', 'debit', 'credit'],
        'description': ['description', 'memo', 'details', 'narration', 'remarks'],
        'reference': ['reference', 'ref', 'check_number', 'invoice_number'],
        'category': ['category', 'type', 'classification', 'gl_code'],
        'account_number': ['account', 'account_number', 'acct', 'account_id'],
        'account_name': ['account_name', 'account_title', 'account_description'],
        'currency': ['currency', 'ccy', 'curr']
    }


def detect_file_encoding(file_path: str) -> str:
    """
    Detect file encoding for proper reading
    """
    import chardet
    
    with open(file_path, 'rb') as f:
        raw_data = f.read(10000)  # Read first 10KB
        result = chardet.detect(raw_data)
        return result['encoding']


def clean_transaction_description(description: str) -> str:
    """
    Clean and standardize transaction description
    """
    if not description:
        return ""
    
    # Convert to lowercase
    description = description.lower()
    
    # Remove extra whitespace
    description = re.sub(r'\s+', ' ', description)
    
    # Remove common prefixes/suffixes
    prefixes_to_remove = ['pos', 'atm', 'transfer', 'payment', 'deposit']
    for prefix in prefixes_to_remove:
        if description.startswith(prefix + ' '):
            description = description[len(prefix):].strip()
    
    # Remove special characters but keep alphanumeric and spaces
    description = re.sub(r'[^\w\s]', '', description)
    
    return description.strip()


def calculate_transaction_hash(transaction_data: Dict[str, Any]) -> str:
    """
    Calculate a hash for transaction deduplication
    """
    import hashlib
    
    # Create a string representation of key fields
    key_fields = [
        str(transaction_data.get('transaction_id', '')),
        str(transaction_data.get('amount', '')),
        str(transaction_data.get('transaction_date', '')),
        str(transaction_data.get('description', '')),
        str(transaction_data.get('reference', ''))
    ]
    
    hash_string = '|'.join(key_fields)
    return hashlib.md5(hash_string.encode()).hexdigest()


def group_transactions_by_date(transactions: List[Dict], days_range: int = 7) -> Dict[str, List[Dict]]:
    """
    Group transactions by date ranges for batch processing
    """
    groups = {}
    
    for transaction in transactions:
        if 'transaction_date' in transaction:
            date_key = transaction['transaction_date'].strftime('%Y-%m-%d')
            if date_key not in groups:
                groups[date_key] = []
            groups[date_key].append(transaction)
    
    return groups


def calculate_reconciliation_metrics(matched_count: int, total_count: int, 
                                   flagged_count: int = 0) -> Dict[str, float]:
    """
    Calculate reconciliation performance metrics
    """
    if total_count == 0:
        return {
            'match_rate': 0.0,
            'flag_rate': 0.0,
            'unmatched_rate': 0.0
        }
    
    match_rate = (matched_count / total_count) * 100
    flag_rate = (flagged_count / total_count) * 100
    unmatched_rate = ((total_count - matched_count) / total_count) * 100
    
    return {
        'match_rate': round(match_rate, 2),
        'flag_rate': round(flag_rate, 2),
        'unmatched_rate': round(unmatched_rate, 2)
    }


def export_transactions_to_csv(transactions: List[Dict], file_path: str) -> bool:
    """
    Export transactions to CSV file
    """
    try:
        df = pd.DataFrame(transactions)
        df.to_csv(file_path, index=False)
        return True
    except Exception as e:
        print(f"Error exporting to CSV: {str(e)}")
        return False


def export_transactions_to_excel(transactions: List[Dict], file_path: str) -> bool:
    """
    Export transactions to Excel file
    """
    try:
        df = pd.DataFrame(transactions)
        df.to_excel(file_path, index=False)
        return True
    except Exception as e:
        print(f"Error exporting to Excel: {str(e)}")
        return False
