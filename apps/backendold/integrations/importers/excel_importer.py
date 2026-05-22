"""
Excel file importer
"""
import openpyxl
import xlrd
from typing import Dict, List, Any, Optional, Iterator
from .base import BaseImporter


class ExcelImporter(BaseImporter):
    """Excel file importer"""
    
    SUPPORTED_EXTENSIONS = ['xlsx', 'xls', 'xlsm']
    SUPPORTED_MIME_TYPES = [
        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        'application/vnd.ms-excel',
        'application/vnd.ms-excel.sheet.macroEnabled.12'
    ]
    
    def __init__(self, file_path: str, import_config: Dict[str, Any] = None):
        super().__init__(file_path, import_config)
        self.sheet_name = self.import_config.get('sheet_name', None)
        self.sheet_index = self.import_config.get('sheet_index', 0)
        self.has_header = self.import_config.get('has_header', True)
        self.skip_rows = self.import_config.get('skip_rows', 0)
        self.max_rows = self.import_config.get('max_rows', None)
    
    def get_file_info(self) -> Dict[str, Any]:
        """Get basic information about the Excel file"""
        try:
            file_extension = self.file_path.lower().split('.')[-1]
            
            if file_extension == 'xlsx':
                return self._get_xlsx_info()
            elif file_extension == 'xls':
                return self._get_xls_info()
            else:
                return {
                    'file_type': 'Excel',
                    'error': f'Unsupported Excel format: {file_extension}'
                }
        except Exception as e:
            self.logger.error(f"Error getting file info: {str(e)}")
            return {
                'file_type': 'Excel',
                'error': str(e)
            }
    
    def _get_xlsx_info(self) -> Dict[str, Any]:
        """Get info for .xlsx files"""
        try:
            workbook = openpyxl.load_workbook(self.file_path, read_only=True)
            sheet_names = workbook.sheetnames
            
            # Get the target sheet
            if self.sheet_name and self.sheet_name in sheet_names:
                sheet = workbook[self.sheet_name]
            else:
                sheet = workbook.worksheets[self.sheet_index]
            
            # Get column names from first row
            columns = []
            for cell in sheet[1]:
                if cell.value:
                    columns.append(str(cell.value).strip())
                else:
                    columns.append('')
            
            # Get sample data
            sample_data = []
            for row in sheet.iter_rows(min_row=1, max_row=min(6, sheet.max_row), values_only=True):
                sample_data.append([str(cell) if cell is not None else '' for cell in row])
            
            workbook.close()
            
            return {
                'file_type': 'Excel',
                'format': 'xlsx',
                'sheet_names': sheet_names,
                'current_sheet': sheet.title,
                'columns': columns,
                'max_row': sheet.max_row,
                'max_column': sheet.max_column,
                'sample_data': sample_data
            }
        except Exception as e:
            return {
                'file_type': 'Excel',
                'format': 'xlsx',
                'error': str(e)
            }
    
    def _get_xls_info(self) -> Dict[str, Any]:
        """Get info for .xls files"""
        try:
            workbook = xlrd.open_workbook(self.file_path)
            sheet_names = workbook.sheet_names()
            
            # Get the target sheet
            if self.sheet_name and self.sheet_name in sheet_names:
                sheet = workbook.sheet_by_name(self.sheet_name)
            else:
                sheet = workbook.sheet_by_index(self.sheet_index)
            
            # Get column names from first row
            columns = []
            for col in range(sheet.ncols):
                cell_value = sheet.cell_value(0, col)
                columns.append(str(cell_value).strip() if cell_value else '')
            
            # Get sample data
            sample_data = []
            for row in range(min(6, sheet.nrows)):
                row_data = []
                for col in range(sheet.ncols):
                    cell_value = sheet.cell_value(row, col)
                    row_data.append(str(cell_value) if cell_value else '')
                sample_data.append(row_data)
            
            return {
                'file_type': 'Excel',
                'format': 'xls',
                'sheet_names': sheet_names,
                'current_sheet': sheet.name,
                'columns': columns,
                'max_row': sheet.nrows,
                'max_column': sheet.ncols,
                'sample_data': sample_data
            }
        except Exception as e:
            return {
                'file_type': 'Excel',
                'format': 'xls',
                'error': str(e)
            }
    
    def parse_file(self) -> Iterator[Dict[str, Any]]:
        """Parse the Excel file and yield raw data rows"""
        try:
            file_extension = self.file_path.lower().split('.')[-1]
            
            if file_extension == 'xlsx':
                yield from self._parse_xlsx()
            elif file_extension == 'xls':
                yield from self._parse_xls()
            else:
                raise ValueError(f'Unsupported Excel format: {file_extension}')
                
        except Exception as e:
            self.logger.error(f"Error parsing Excel file: {str(e)}")
            raise
    
    def _parse_xlsx(self) -> Iterator[Dict[str, Any]]:
        """Parse .xlsx files"""
        workbook = openpyxl.load_workbook(self.file_path, read_only=True)
        
        try:
            # Get the target sheet
            if self.sheet_name and self.sheet_name in workbook.sheetnames:
                sheet = workbook[self.sheet_name]
            else:
                sheet = workbook.worksheets[self.sheet_index]
            
            # Get column names
            columns = []
            for cell in sheet[1]:
                if cell.value:
                    columns.append(str(cell.value).strip())
                else:
                    columns.append('')
            
            # Parse data rows
            row_number = 0
            start_row = 2 if self.has_header else 1  # Skip header row if present
            start_row += self.skip_rows  # Skip additional rows if specified
            
            for row in sheet.iter_rows(min_row=start_row, values_only=True):
                row_number += 1
                
                # Check max rows limit
                if self.max_rows and row_number > self.max_rows:
                    break
                
                # Create row dictionary
                row_data = {}
                for i, cell_value in enumerate(row):
                    if i < len(columns) and columns[i]:  # Only include non-empty column names
                        row_data[columns[i]] = str(cell_value) if cell_value is not None else ''
                
                yield row_data
                
        finally:
            workbook.close()
    
    def _parse_xls(self) -> Iterator[Dict[str, Any]]:
        """Parse .xls files"""
        workbook = xlrd.open_workbook(self.file_path)
        
        try:
            # Get the target sheet
            if self.sheet_name and self.sheet_name in workbook.sheet_names():
                sheet = workbook.sheet_by_name(self.sheet_name)
            else:
                sheet = workbook.sheet_by_index(self.sheet_index)
            
            # Get column names
            columns = []
            for col in range(sheet.ncols):
                cell_value = sheet.cell_value(0, col)
                columns.append(str(cell_value).strip() if cell_value else '')
            
            # Parse data rows
            row_number = 0
            start_row = 1 if self.has_header else 0  # Skip header row if present
            start_row += self.skip_rows  # Skip additional rows if specified
            
            for row in range(start_row, sheet.nrows):
                row_number += 1
                
                # Check max rows limit
                if self.max_rows and row_number > self.max_rows:
                    break
                
                # Create row dictionary
                row_data = {}
                for col in range(sheet.ncols):
                    if col < len(columns) and columns[col]:  # Only include non-empty column names
                        cell_value = sheet.cell_value(row, col)
                        row_data[columns[col]] = str(cell_value) if cell_value else ''
                
                yield row_data
                
        finally:
            workbook.release_resources()
    
    def get_sheet_info(self) -> List[Dict[str, Any]]:
        """Get information about all sheets in the Excel file"""
        try:
            file_extension = self.file_path.lower().split('.')[-1]
            
            if file_extension == 'xlsx':
                workbook = openpyxl.load_workbook(self.file_path, read_only=True)
                sheet_info = []
                for sheet in workbook.worksheets:
                    sheet_info.append({
                        'name': sheet.title,
                        'max_row': sheet.max_row,
                        'max_column': sheet.max_column
                    })
                workbook.close()
                return sheet_info
            elif file_extension == 'xls':
                workbook = xlrd.open_workbook(self.file_path)
                sheet_info = []
                for sheet in workbook.sheets():
                    sheet_info.append({
                        'name': sheet.name,
                        'max_row': sheet.nrows,
                        'max_column': sheet.ncols
                    })
                workbook.release_resources()
                return sheet_info
            else:
                return []
        except Exception as e:
            self.logger.error(f"Error getting sheet info: {str(e)}")
            return []
    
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
