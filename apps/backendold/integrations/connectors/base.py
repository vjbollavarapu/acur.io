"""
Base connector class for all API-based integrations
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from datetime import datetime, date
import logging
from django.utils import timezone

logger = logging.getLogger(__name__)


class BaseConnector(ABC):
    """Base class for all API connectors"""
    
    def __init__(self, connector, credentials):
        self.connector = connector
        self.credentials = credentials
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    @abstractmethod
    def authenticate(self) -> bool:
        """Authenticate with the external system"""
        pass
    
    @abstractmethod
    def test_connection(self) -> Dict[str, Any]:
        """Test the connection to the external system"""
        pass
    
    @abstractmethod
    def fetch_transactions(self, start_date: date, end_date: date, **kwargs) -> List[Dict[str, Any]]:
        """Fetch transactions from the external system"""
        pass
    
    @abstractmethod
    def fetch_accounts(self) -> List[Dict[str, Any]]:
        """Fetch chart of accounts from the external system"""
        pass
    
    @abstractmethod
    def normalize_transaction(self, raw_transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize a transaction to standard schema"""
        pass
    
    def validate_credentials(self) -> Dict[str, Any]:
        """Validate the provided credentials"""
        try:
            return self.test_connection()
        except Exception as e:
            self.logger.error(f"Credential validation failed: {str(e)}")
            return {
                'valid': False,
                'error': str(e),
                'timestamp': timezone.now()
            }
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get the health status of the connector"""
        try:
            test_result = self.test_connection()
            return {
                'healthy': test_result.get('success', False),
                'last_check': timezone.now(),
                'response_time': test_result.get('response_time', 0),
                'error': test_result.get('error')
            }
        except Exception as e:
            return {
                'healthy': False,
                'last_check': timezone.now(),
                'error': str(e)
            }
    
    def log_sync_activity(self, activity_type: str, details: Dict[str, Any]):
        """Log synchronization activity"""
        self.logger.info(f"Sync activity: {activity_type}", extra=details)


class StandardTransactionSchema:
    """Standard transaction schema for normalization"""
    
    REQUIRED_FIELDS = [
        'transaction_date',
        'account_code',
        'account_name',
        'description',
        'reference'
    ]
    
    OPTIONAL_FIELDS = [
        'debit_amount',
        'credit_amount',
        'tax_code',
        'tax_amount',
        'currency',
        'exchange_rate',
        'source_system',
        'source_id',
        'created_at',
        'updated_at'
    ]
    
    @classmethod
    def validate_transaction(cls, transaction: Dict[str, Any]) -> Dict[str, List[str]]:
        """Validate a normalized transaction"""
        errors = []
        warnings = []
        
        # Check required fields
        for field in cls.REQUIRED_FIELDS:
            if field not in transaction or transaction[field] is None:
                errors.append(f"Missing required field: {field}")
        
        # Validate amounts
        debit = transaction.get('debit_amount', 0) or 0
        credit = transaction.get('credit_amount', 0) or 0
        
        if debit < 0:
            errors.append("Debit amount cannot be negative")
        if credit < 0:
            errors.append("Credit amount cannot be negative")
        
        if debit > 0 and credit > 0:
            warnings.append("Both debit and credit amounts are present")
        
        if debit == 0 and credit == 0:
            errors.append("At least one amount (debit or credit) must be present")
        
        # Validate date
        if 'transaction_date' in transaction:
            if not isinstance(transaction['transaction_date'], (date, datetime)):
                errors.append("Transaction date must be a valid date")
        
        return {
            'errors': errors,
            'warnings': warnings
        }
    
    @classmethod
    def normalize_amount(cls, amount: Any) -> float:
        """Normalize amount to float"""
        if amount is None:
            return 0.0
        
        try:
            # Remove currency symbols and commas
            if isinstance(amount, str):
                amount = amount.replace('$', '').replace(',', '').replace('(', '-').replace(')', '')
            
            return float(amount)
        except (ValueError, TypeError):
            return 0.0
    
    @classmethod
    def normalize_date(cls, date_value: Any) -> Optional[date]:
        """Normalize date to date object"""
        if date_value is None:
            return None
        
        if isinstance(date_value, date):
            return date_value
        
        if isinstance(date_value, datetime):
            return date_value.date()
        
        if isinstance(date_value, str):
            try:
                # Try common date formats
                for fmt in ['%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y', '%Y-%m-%d %H:%M:%S']:
                    try:
                        parsed = datetime.strptime(date_value, fmt)
                        return parsed.date()
                    except ValueError:
                        continue
            except Exception:
                pass
        
        return None
