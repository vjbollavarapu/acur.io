"""
CSV file importer
"""
import csv
import io
from typing import Dict, List, Any, Optional, Iterator
from .base import BaseImporter


class CSVImporter(BaseImporter):
    """CSV file importer"""
    
    SUPPORTED_EXTENSIONS = ['csv', 'txt']
    SUPPORTED_MIME_TYPES = [
        'text/csv',
        'text/plain',
        'application/csv',
        'text/comma-separated-values'
    ]
    
    def __init__(self, file_path: str, import_config: Dict[str, Any] = None):
        super().__init__(file_path, import_config)
        self.delimiter = self.import_config.get('delimiter', ',')
        self.quote_char = self.import_config.get('quote_char', '"')
        self.encoding = self.import_config.get('encoding', 'utf-8')
        self.has_header = self.import_config.get('has_header', True)
        self.skip_rows = self.import_config.get('skip_rows', 0)
    
    def get_file_info(self) -> Dict[str, Any]:
        """Get basic information about the CSV file"""
        try:
            with open(self.file_path, 'r', encoding=self.encoding) as file:
                # Read first few lines to analyze structure
                sample_lines = []
                for i, line in enumerate(file):
                    if i >= 5:  # Read first 5 lines
                        break
                    sample_lines.append(line.strip())
                
                # Detect delimiter if not specified
                if self.delimiter == ',':
                    import csv
                    sniffer = csv.Sniffer()
                    try:
                        sample = '\n'.join(sample_lines[:3])
                        self.delimiter = sniffer.sniff(sample).delimiter
                    except:
                        pass  # Use default delimiter
                
                # Get column names
                if sample_lines:
                    reader = csv.reader([sample_lines[0]], delimiter=self.delimiter)
                    columns = next(reader)
                else:
                    columns = []
                
                return {
                    'file_type': 'CSV',
                    'delimiter': self.delimiter,
                    'quote_char': self.quote_char,
                    'encoding': self.encoding,
                    'has_header': self.has_header,
                    'columns': columns,
                    'sample_lines': sample_lines
                }
        except Exception as e:
            self.logger.error(f"Error getting file info: {str(e)}")
            return {
                'file_type': 'CSV',
                'error': str(e)
            }
    
    def parse_file(self) -> Iterator[Dict[str, Any]]:
        """Parse the CSV file and yield raw data rows"""
        try:
            with open(self.file_path, 'r', encoding=self.encoding) as file:
                reader = csv.DictReader(
                    file,
                    delimiter=self.delimiter,
                    quotechar=self.quote_char
                )
                
                row_number = 0
                for row in reader:
                    row_number += 1
                    
                    # Skip rows if specified
                    if row_number <= self.skip_rows:
                        continue
                    
                    # Clean up the row data
                    cleaned_row = {}
                    for key, value in row.items():
                        if key:  # Skip empty column names
                            cleaned_key = key.strip()
                            cleaned_value = value.strip() if value else ''
                            cleaned_row[cleaned_key] = cleaned_value
                    
                    yield cleaned_row
                    
        except Exception as e:
            self.logger.error(f"Error parsing CSV file: {str(e)}")
            raise
    
    def get_column_mapping_suggestions(self) -> Dict[str, List[str]]:
        """Get suggestions for column mappings based on column names"""
        suggestions = {}
        
        try:
            file_info = self.get_file_info()
            columns = file_info.get('columns', [])
            
            # Map columns to standard fields based on name similarity
            for column in columns:
                column_lower = column.lower().strip()
                
                # Date fields
                if any(keyword in column_lower for keyword in ['date', 'time', 'created', 'posted']):
                    suggestions.setdefault('transaction_date', []).append(column)
                
                # Account fields
                elif any(keyword in column_lower for keyword in ['account', 'gl', 'code']):
                    if 'name' in column_lower or 'desc' in column_lower:
                        suggestions.setdefault('account_name', []).append(column)
                    else:
                        suggestions.setdefault('account_code', []).append(column)
                
                # Amount fields
                elif any(keyword in column_lower for keyword in ['debit', 'dr']):
                    suggestions.setdefault('debit_amount', []).append(column)
                elif any(keyword in column_lower for keyword in ['credit', 'cr']):
                    suggestions.setdefault('credit_amount', []).append(column)
                elif any(keyword in column_lower for keyword in ['amount', 'value', 'total']):
                    # Could be either debit or credit, suggest both
                    suggestions.setdefault('debit_amount', []).append(column)
                    suggestions.setdefault('credit_amount', []).append(column)
                
                # Description fields
                elif any(keyword in column_lower for keyword in ['description', 'memo', 'narration', 'details']):
                    suggestions.setdefault('description', []).append(column)
                
                # Reference fields
                elif any(keyword in column_lower for keyword in ['reference', 'ref', 'document', 'invoice', 'receipt']):
                    suggestions.setdefault('reference', []).append(column)
                
                # Tax fields
                elif any(keyword in column_lower for keyword in ['tax', 'vat', 'gst', 'rate']):
                    suggestions.setdefault('tax_code', []).append(column)
            
            return suggestions
            
        except Exception as e:
            self.logger.error(f"Error getting column mapping suggestions: {str(e)}")
            return {}
    
    def validate_file_structure(self) -> Dict[str, Any]:
        """Validate the CSV file structure"""
        errors = []
        warnings = []
        
        try:
            file_info = self.get_file_info()
            columns = file_info.get('columns', [])
            
            if not columns:
                errors.append("No columns found in CSV file")
                return {'valid': False, 'errors': errors, 'warnings': warnings}
            
            # Check for duplicate columns
            if len(columns) != len(set(columns)):
                warnings.append("Duplicate column names found")
            
            # Check for empty column names
            empty_columns = [i for i, col in enumerate(columns) if not col.strip()]
            if empty_columns:
                errors.append(f"Empty column names found at positions: {empty_columns}")
            
            # Check for required columns (at least one amount column)
            has_amount_column = any(
                any(keyword in col.lower() for keyword in ['amount', 'debit', 'credit', 'value'])
                for col in columns
            )
            if not has_amount_column:
                warnings.append("No obvious amount columns found")
            
            return {
                'valid': len(errors) == 0,
                'errors': errors,
                'warnings': warnings,
                'column_count': len(columns),
                'columns': columns
            }
            
        except Exception as e:
            return {
                'valid': False,
                'errors': [f"Error validating file structure: {str(e)}"],
                'warnings': []
            }
