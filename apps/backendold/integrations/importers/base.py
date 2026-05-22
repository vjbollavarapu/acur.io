"""
Base importer class for file-based data imports
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Iterator
from datetime import datetime, date
import logging
import os
from django.core.files.uploadedfile import UploadedFile

logger = logging.getLogger(__name__)


class BaseImporter(ABC):
    """Base class for all file importers"""
    
    SUPPORTED_EXTENSIONS = []
    SUPPORTED_MIME_TYPES = []
    
    def __init__(self, file_path: str, import_config: Dict[str, Any] = None):
        self.file_path = file_path
        self.import_config = import_config or {}
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        
        # Standard field mappings
        self.field_mappings = self.import_config.get('field_mappings', {})
        self.validation_rules = self.import_config.get('validation_rules', {})
        
        # Default field mappings
        self.default_mappings = {
            'transaction_date': ['date', 'transaction_date', 'txn_date', 'posting_date'],
            'account_code': ['account_code', 'account', 'gl_account', 'account_number'],
            'account_name': ['account_name', 'account_description', 'description'],
            'debit_amount': ['debit', 'debit_amount', 'dr', 'debit_amt'],
            'credit_amount': ['credit', 'credit_amount', 'cr', 'credit_amt'],
            'description': ['description', 'memo', 'narration', 'details', 'reference'],
            'reference': ['reference', 'ref', 'document_number', 'doc_number', 'invoice_number'],
            'tax_code': ['tax_code', 'tax', 'vat_code', 'gst_code']
        }
    
    @classmethod
    def can_handle_file(cls, file_path: str, mime_type: str = None) -> bool:
        """Check if this importer can handle the given file"""
        # Check file extension
        _, ext = os.path.splitext(file_path.lower())
        if ext[1:] in cls.SUPPORTED_EXTENSIONS:
            return True
        
        # Check MIME type if provided
        if mime_type and mime_type in cls.SUPPORTED_MIME_TYPES:
            return True
        
        return False
    
    @abstractmethod
    def parse_file(self) -> Iterator[Dict[str, Any]]:
        """Parse the file and yield raw data rows"""
        pass
    
    @abstractmethod
    def get_file_info(self) -> Dict[str, Any]:
        """Get basic information about the file"""
        pass
    
    def normalize_data(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize raw data to standard schema"""
        normalized = {}
        
        # Apply field mappings
        for standard_field, source_fields in self.default_mappings.items():
            value = None
            
            # Check custom mappings first
            if standard_field in self.field_mappings:
                custom_field = self.field_mappings[standard_field]
                if custom_field in raw_data:
                    value = raw_data[custom_field]
            else:
                # Check default field names
                for source_field in source_fields:
                    if source_field in raw_data:
                        value = raw_data[source_field]
                        break
            
            # Apply transformations
            if value is not None:
                normalized[standard_field] = self._transform_field(standard_field, value)
        
        return normalized
    
    def _transform_field(self, field_name: str, value: Any) -> Any:
        """Transform field value based on field type"""
        if value is None or value == '':
            return None
        
        # Date fields
        if field_name == 'transaction_date':
            return self._parse_date(value)
        
        # Amount fields
        elif field_name in ['debit_amount', 'credit_amount']:
            return self._parse_amount(value)
        
        # String fields
        elif field_name in ['account_code', 'account_name', 'description', 'reference', 'tax_code']:
            return str(value).strip()
        
        return value
    
    def _parse_date(self, date_value: Any) -> Optional[date]:
        """Parse date from various formats"""
        if date_value is None:
            return None
        
        if isinstance(date_value, date):
            return date_value
        
        if isinstance(date_value, datetime):
            return date_value.date()
        
        if isinstance(date_value, str):
            date_value = date_value.strip()
            
            # Try common date formats
            date_formats = [
                '%Y-%m-%d',
                '%d/%m/%Y',
                '%m/%d/%Y',
                '%d-%m-%Y',
                '%m-%d-%Y',
                '%Y/%m/%d',
                '%d.%m.%Y',
                '%m.%d.%Y',
                '%Y.%m.%d',
                '%d %m %Y',
                '%m %d %Y',
                '%Y %m %d'
            ]
            
            for fmt in date_formats:
                try:
                    parsed = datetime.strptime(date_value, fmt)
                    return parsed.date()
                except ValueError:
                    continue
        
        return None
    
    def _parse_amount(self, amount_value: Any) -> Optional[float]:
        """Parse amount from various formats"""
        if amount_value is None:
            return None
        
        try:
            # Convert to string and clean
            if isinstance(amount_value, str):
                # Remove currency symbols, commas, and parentheses
                cleaned = amount_value.replace('$', '').replace(',', '').replace('(', '-').replace(')', '')
                # Handle negative amounts in parentheses
                if cleaned.startswith('-'):
                    cleaned = '-' + cleaned[1:]
                return float(cleaned)
            else:
                return float(amount_value)
        except (ValueError, TypeError):
            return None
    
    def validate_record(self, record: Dict[str, Any]) -> Dict[str, List[str]]:
        """Validate a normalized record"""
        errors = []
        warnings = []
        
        # Required field validation
        required_fields = ['transaction_date', 'account_code', 'description']
        for field in required_fields:
            if not record.get(field):
                errors.append(f"Missing required field: {field}")
        
        # Amount validation
        debit = record.get('debit_amount', 0) or 0
        credit = record.get('credit_amount', 0) or 0
        
        if debit < 0:
            errors.append("Debit amount cannot be negative")
        if credit < 0:
            errors.append("Credit amount cannot be negative")
        
        if debit > 0 and credit > 0:
            warnings.append("Both debit and credit amounts are present")
        
        if debit == 0 and credit == 0:
            errors.append("At least one amount (debit or credit) must be present")
        
        # Date validation
        if record.get('transaction_date'):
            if not isinstance(record['transaction_date'], date):
                errors.append("Invalid transaction date format")
        
        # Custom validation rules
        for field, rules in self.validation_rules.items():
            if field in record:
                value = record[field]
                
                # Required validation
                if rules.get('required') and not value:
                    errors.append(f"Field {field} is required")
                
                # Length validation
                if 'max_length' in rules and value and len(str(value)) > rules['max_length']:
                    errors.append(f"Field {field} exceeds maximum length of {rules['max_length']}")
                
                # Pattern validation
                if 'pattern' in rules and value:
                    import re
                    if not re.match(rules['pattern'], str(value)):
                        errors.append(f"Field {field} does not match required pattern")
        
        return {
            'errors': errors,
            'warnings': warnings
        }
    
    def get_sample_data(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get sample data from the file for preview"""
        sample_data = []
        count = 0
        
        try:
            for raw_data in self.parse_file():
                if count >= limit:
                    break
                
                normalized = self.normalize_data(raw_data)
                sample_data.append(normalized)
                count += 1
        except Exception as e:
            self.logger.error(f"Error getting sample data: {str(e)}")
        
        return sample_data
    
    def get_file_statistics(self) -> Dict[str, Any]:
        """Get statistics about the file"""
        total_rows = 0
        valid_rows = 0
        invalid_rows = 0
        
        try:
            for raw_data in self.parse_file():
                total_rows += 1
                normalized = self.normalize_data(raw_data)
                validation = self.validate_record(normalized)
                
                if not validation['errors']:
                    valid_rows += 1
                else:
                    invalid_rows += 1
        except Exception as e:
            self.logger.error(f"Error calculating file statistics: {str(e)}")
        
        return {
            'total_rows': total_rows,
            'valid_rows': valid_rows,
            'invalid_rows': invalid_rows,
            'validity_rate': (valid_rows / total_rows * 100) if total_rows > 0 else 0
        }
